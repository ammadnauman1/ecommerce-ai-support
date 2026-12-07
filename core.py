import numpy as np


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


def predict_proba(E, W, b):
    return softmax(E @ W + b)


def accuracy(E, y, W, b):
    return float((predict_proba(E, W, b).argmax(1) == y).mean())


def train_head(X, y, W0, b0, n_cls, sw=None, epochs=200, lr=5e-3, l2=1e-4):
    """Softmax head, purane weights se shuru, Adam optimizer (numpy)."""
    X = X.astype(np.float32)
    n, d = X.shape
    W = np.zeros((d, n_cls), np.float32)
    b = np.zeros(n_cls, np.float32)
    k = W0.shape[1]
    W[:, :k], b[:k] = W0, b0
    Y = np.eye(n_cls, dtype=np.float32)[y]
    sw = np.ones(n, np.float32) if sw is None else sw.astype(np.float32)
    sw = sw / sw.sum()
    m = [np.zeros_like(W), np.zeros_like(b)]
    v = [np.zeros_like(W), np.zeros_like(b)]
    for t in range(1, epochs + 1):
        G = (softmax(X @ W + b) - Y) * sw[:, None]
        grads = [X.T @ G + l2 * W, G.sum(0)]
        for i, p in enumerate((W, b)):
            m[i] = 0.9 * m[i] + 0.1 * grads[i]
            v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
            p -= lr * (m[i] / (1 - 0.9 ** t)) / (np.sqrt(v[i] / (1 - 0.999 ** t)) + 1e-8)
    return W, b


def learn_new_class(Xr, yr, W, b, new_train, new_val, Xte, yte, max_drop=0.03, min_new_acc=0.8):
    """Naya sound sikhao (replay ke saath) aur check karo ke purane sounds na bhoolein."""
    n_old = W.shape[1]
    X = np.vstack([Xr, new_train])
    y = np.concatenate([yr, np.full(len(new_train), n_old)])
    sw = np.ones(len(y), np.float32)
    per_class = len(Xr) / n_old
    sw[len(Xr):] = float(np.clip(per_class / len(new_train), 1, 20))   # naye class ko barabar wazan
    W2, b2 = train_head(X, y, W, b, n_old + 1, sw)

    old_before = accuracy(Xte, yte, W, b)
    old_after = accuracy(Xte, yte, W2, b2)
    new_acc = float((predict_proba(new_val, W2, b2).argmax(1) == n_old).mean())
    accepted = bool(old_after >= old_before - max_drop and new_acc >= min_new_acc)
    return dict(W=W2, b=b2, old_before=old_before, old_after=old_after,
                new_acc=new_acc, accepted=accepted)
