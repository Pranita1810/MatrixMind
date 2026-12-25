import numpy as np

#TOKEN BUILDING
text = "hello world"
vocab = sorted(set(text))
encoder = {char : i for i, char in enumerate(vocab)}
decoder = {i : char for char, i in encoder.items()}
token = np.array([encoder[i] for i in text])

#TOKEN EMBEDDING
embedding_dim = 4
embedding_matrix = np.random.randn(len(vocab), embedding_dim)
embeddings = embedding_matrix[token]

#POSITIONAL EMBEDDING
position = np.arange(len(token))
position_matrix = np.random.randn(len(token), embedding_dim)
position_embeddings = position_matrix[position]
x = embeddings + position_embeddings
print(x)    