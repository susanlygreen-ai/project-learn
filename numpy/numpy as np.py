import numpy as np

canvas=np.random.randint(0,256,(10,10),dtype=np.uint8)

print("Canvas:")

print(canvas)



# Create a 10x10 canvas with random integers between 0 and 255

print(f"The shape of the canvas is {canvas.shape}")

print(f"The size of the canvas is {canvas.size}")

print(f"The data type of the canvas is {canvas.dtype}")

print(f"The minimum value of the canvas is {canvas.min()}")

print(f"The maximum value of the canvas is {canvas.max()}")

print(f"The mean value of the canvas is {canvas.mean()}")

print(f"The median value of the canvas is {np.median(canvas)}")

vals, counts = np.unique(canvas, return_counts=True)

print(f"The mode value of the canvas is {vals[counts.argmax()]}")

print(f"The standard deviation of the canvas is {canvas.std()}")

print(f"The variance of the canvas is {canvas.var()}")

print(f"The correlation of the canvas is:\n{np.corrcoef(canvas)}")

print(f"The covariance of the canvas is:\n{np.cov(canvas)}")

flat = canvas.astype(np.float64).ravel()

m, s = flat.mean(), flat.std()

skewness = 0.0 if s == 0 else np.mean(((flat - m) / s) ** 3)

print(f"The skewness of the canvas is {skewness}")
# %%
print(f"\n",np.zeros((5,5)))
print(f"\n",np.ones((5,5)))
print(f"\n",np.eye(5))
print(f"\n",np.full((5,5),10))
print(f"\n",np.empty((5,5)))

