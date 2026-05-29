from pathlib import Path
import re
import sys

from playwright.sync_api import sync_playwright, Error as PlaywrightError
import pandas as pd

# 商品卡片根节点（示例：#item_id_12299141836）
TAOBAO_PRODUCT_SELECTOR = '[id^="item_id_"]'

TAOBAO_TITLE_SELECTORS = [
    '[class*="descWrapper"] a[title]',
    '[class*="descWrapper"] a',
    '[class*="title--"]',
    '[class*="Title--"]',
    '[class*="descWrapper"]',
]

TAOBAO_PRICE_SELECTORS = [
    '[class*="innerPrice"]',
    '[class*="priceInt"]',
    '[class*="priceWrapper"]',
    '[class*="priceWrap"]',
    '[class*="realPrice"]',
    '[class*="Price--"]',
    '[class*="price--"]',
]

# 滑块 / 人机验证常见文案（页面出现即暂停，等你手动处理）
CAPTCHA_HINTS = (
    '请拖动下方滑块',
    '完成验证',
    '验证失败',
    '请点击框体重试',
)

BASE_DIR = Path(__file__).resolve().parent
USER_DATA_DIR = BASE_DIR / '.browser_profile'
AUTH_STATE_PATH = BASE_DIR / 'taobao_auth.json'


def log(msg: str) -> None:
    """避免 Windows 终端 GBK 无法打印 emoji 导致崩溃。"""
    try:
        print(msg, flush=True)
    except UnicodeEncodeError:
        print(msg.encode(sys.stdout.encoding or 'utf-8', errors='replace').decode(
            sys.stdout.encoding or 'utf-8', errors='replace'
        ), flush=True)


def _first_matching_text(parent, selectors):
    for selector in selectors:
        el = parent.query_selector(selector)
        if not el:
            continue
        if selector.endswith('a[title]'):
            text = (el.get_attribute('title') or '').strip()
        else:
            text = el.inner_text().strip()
        if text:
            return text
    return ''


def _extract_price_text(item):
    for selector in TAOBAO_PRICE_SELECTORS:
        el = item.query_selector(selector)
        if not el:
            continue
        text = el.inner_text().strip()
        if text and re.search(r'[\d¥￥.]', text):
            return text

    for el in item.query_selector_all('[class*="price"], [class*="Price"]'):
        text = el.inner_text().strip()
        if text and re.search(r'[\d¥￥]', text):
            return text
    return ''


def extract_taobao_products(page):
    js_result = page.evaluate(
        """() => {
        const cards = document.querySelectorAll('[id^="item_id_"]');
        const titleFromDesc = (desc) => {
            if (!desc) return '';
            const link = desc.querySelector('a');
            if (link) {
                const t = (link.getAttribute('title') || link.innerText || '').trim();
                if (t) return t;
            }
            return (desc.innerText || '').trim();
        };
        const priceFromCard = (card) => {
            const sels = [
                '[class*="innerPrice"]', '[class*="priceInt"]',
                '[class*="priceWrapper"]', '[class*="priceWrap"]',
                '[class*="realPrice"]', '[class*="Price--"]', '[class*="price--"]'
            ];
            for (const sel of sels) {
                const el = card.querySelector(sel);
                const t = el ? el.innerText.trim() : '';
                if (t && /[\\d¥￥.]/.test(t)) return t;
            }
            for (const el of card.querySelectorAll('[class*="price"], [class*="Price"]')) {
                const t = el.innerText.trim();
                if (t && /[\\d¥￥]/.test(t)) return t;
            }
            return '';
        };
        return Array.from(cards).map((card) => ({
            item_id: card.id.replace(/^item_id_/, ''),
            title: titleFromDesc(card.querySelector('[class*="descWrapper"]')),
            price: priceFromCard(card),
        })).filter((row) => row.title || row.price);
    }"""
    )

    if js_result:
        return js_result

    rows = []
    for item in page.query_selector_all(TAOBAO_PRODUCT_SELECTOR):
        item_id = (item.get_attribute('id') or '').replace('item_id_', '')
        title = _first_matching_text(item, TAOBAO_TITLE_SELECTORS)
        price = _extract_price_text(item)
        if title or price:
            rows.append({'item_id': item_id, 'title': title, 'price': price})
    return rows


def is_captcha_page(page) -> bool:
    try:
        body_text = page.locator('body').inner_text(timeout=3000)
    except PlaywrightError:
        return False
    return any(hint in body_text for hint in CAPTCHA_HINTS)


def has_product_list(page) -> bool:
    return page.locator(TAOBAO_PRODUCT_SELECTOR).first.count() > 0


def wait_for_products(page, timeout_seconds: int = 300) -> bool:
    """
    轮询等待商品列表出现。
    若检测到滑块验证，会在终端提示你手动拖动；验证通过后自动继续。
    """
    captcha_warned = False
    poll_ms = 2000
    max_attempts = max(1, (timeout_seconds * 1000) // poll_ms)

    log(
        f'\n请在浏览器中：1) 完成登录  2) 若有滑块请手动拖动通过  3) 确认已进入搜索结果页'
        f'\n最多等待 {timeout_seconds} 秒...\n'
    )

    for _ in range(max_attempts):
        if has_product_list(page):
            return True

        if is_captcha_page(page):
            if not captcha_warned:
                log(
                    '[提示] 检测到淘宝滑块/人机验证弹窗。'
                    '请在浏览器中手动拖动滑块（失败可点击框体重试），'
                    '通过后会自动继续，请勿关闭窗口。'
                )
                captcha_warned = True
        elif captcha_warned:
            log('[提示] 验证弹窗似乎已消失，继续等待商品列表加载...')

        page.wait_for_timeout(poll_ms)

    return False


def save_session(context) -> None:
    try:
        context.storage_state(path=str(AUTH_STATE_PATH))
        log(f'[OK] 已保存登录状态到 {AUTH_STATE_PATH.name}，下次运行更易通过验证。')
    except Exception as e:
        log(f'[WARN] 保存登录状态失败: {e}')


def create_browser_context(p):
    """使用持久化用户目录 + 本机 Chrome，降低被识别为自动化脚本的概率。"""
    USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

    launch_kwargs = {
        'user_data_dir': str(USER_DATA_DIR),
        'headless': False,
        'locale': 'zh-CN',
        'viewport': {'width': 1440, 'height': 900},
        'args': ['--disable-blink-features=AutomationControlled'],
    }

    try:
        return p.chromium.launch_persistent_context(channel='chrome', **launch_kwargs)
    except PlaywrightError:
        log('[WARN] 未找到本机 Chrome，改用 Playwright 自带 Chromium。')
        return p.chromium.launch_persistent_context(**launch_kwargs)


def scrape_to_excel(url, output_filename='data.xlsx', manual_wait_seconds=300):
    scraped_data = []
    context = None

    with sync_playwright() as p:
        try:
            log('正在启动浏览器（使用持久化配置，减轻反复验证）...')
            context = create_browser_context(p)
            page = context.pages[0] if context.pages else context.new_page()

            log(f'正在打开: {url}')
            page.goto(url, timeout=60000, wait_until='domcontentloaded')

            if not wait_for_products(page, timeout_seconds=manual_wait_seconds):
                raise PlaywrightError(
                    f'超时：{manual_wait_seconds} 秒内未检测到商品列表。'
                    '请确认已通过滑块验证并停留在搜索结果页。'
                )

            save_session(context)

            page.evaluate('window.scrollTo(0, document.body.scrollHeight / 3)')
            page.wait_for_timeout(1500)

            log('已检测到商品列表，开始提取数据...')
            products = extract_taobao_products(page)

            if not products:
                log('[WARN] 页面上有商品节点，但未能解析出标题或价格。')
            else:
                for row in products:
                    scraped_data.append({
                        '商品ID': row.get('item_id', ''),
                        '商品名称': row.get('title') or '未知名称',
                        '商品价格': row.get('price') or '未知价格',
                    })
                log(f'[OK] 成功解析 {len(scraped_data)} 条商品。')

        except PlaywrightError as pe:
            log(f'[ERROR] Playwright 错误: {pe}')
        except Exception as e:
            log(f'[ERROR] 未知错误: {e}')
        finally:
            log('正在关闭浏览器...')
            if context:
                context.close()

    if scraped_data:
        try:
            log('正在保存 Excel...')
            pd.DataFrame(scraped_data).to_excel(output_filename, index=False)
            log(f'[OK] 共导出 {len(scraped_data)} 条到 {output_filename}')
        except Exception as e:
            log(f'[ERROR] 导出 Excel 失败（文件是否被占用）: {e}')
    else:
        log('[WARN] 未抓取到数据，未生成 Excel。')


if __name__ == '__main__':
    TARGET_URL = (
        'https://www.taobao.com'
    )
    scrape_to_excel(TARGET_URL)
