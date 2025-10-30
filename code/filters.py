import numpy as np
from im2col import im2col

def conv2d_im2col(img, weight, bias=0.0, stride=1, padding=0, dilation=1):
    """TODO: Convolve a grayscale image with filters using im2col.
    Args:
        img: (H, W) in [0,1]
        weight: (C_out, 1, kH, kW)
        bias: float or (C_out,)
    Returns:
        out: (C_out, H_out, W_out)
    Steps to implement:
      1) Use im2col to get columns of shape (kH*kW, outHW).
      2) Reshape weight to (C_out, kH*kW) and matrix-multiply.
      3) Add bias and reshape back to (C_out, H_out, W_out).
    """
    # Convert inputs to numpy arrays
    img = np.asarray(img)
    weight = np.asarray(weight)

    # img: (H, W) -> add channel dimension -> (C=1, H, W)
    if img.ndim != 2:
        raise ValueError("img must be a 2D array (H, W) for a grayscale image")
    x = img[np.newaxis, :, :]

    # weight: (C_out, C_in, kH, kW)
    if weight.ndim != 4:
        raise ValueError("weight must be shape (C_out, C_in, kH, kW)")
    C_out, C_in, kH, kW = weight.shape

    # Use im2col to get columns: shape (C_in*kH*kW, outHW)
    cols = im2col(x, kH, kW, stride=stride, padding=padding, dilation=dilation)

    # Reshape weight to (C_out, C_in*kH*kW) and multiply
    weight_flat = weight.reshape(C_out, -1)
    out_cols = weight_flat.dot(cols)  # (C_out, outHW)

    # Add bias: support scalar or (C_out,) vector
    b = np.asarray(bias)
    if b.ndim == 0:
        out_cols = out_cols + float(b)
    else:
        if b.shape[0] != C_out:
            raise ValueError("bias length must match number of output channels")
        out_cols = out_cols + b.reshape(C_out, 1)

    # Compute output spatial dimensions so we can reshape
    def _pair(x):
        if isinstance(x, (tuple, list)) and len(x) == 2:
            return int(x[0]), int(x[1])
        return int(x), int(x)

    H, W = img.shape
    sH, sW = _pair(stride)
    pH, pW = _pair(padding)
    dH, dW = _pair(dilation)
    kH_eff = dH * (kH - 1) + 1
    kW_eff = dW * (kW - 1) + 1
    H_out = (H + 2 * pH - kH_eff) // sH + 1
    W_out = (W + 2 * pW - kW_eff) // sW + 1

    out = out_cols.reshape(C_out, H_out, W_out)
    return out

def kernels():
    gaussian_3x3 = (1/16.0) * np.array([[1,2,1],[2,4,2],[1,2,1]], dtype=np.float32)
    sharpen_3x3  = np.array([[0,-1,0],[-1,5,-1],[0,-1,0]], dtype=np.float32)
    sobel_x = np.array([[-1,0,1],[-2,0,2],[-1,0,1]], dtype=np.float32)
    sobel_y = np.array([[-1,-2,-1],[0,0,0],[1,2,1]], dtype=np.float32)
    def pack(*mats):
        return np.stack([m[np.newaxis, :, :] for m in mats], axis=0)
    return {
        "gaussian_3x3": pack(gaussian_3x3),
        "sharpen_3x3":  pack(sharpen_3x3),
        "sobel_x":      pack(sobel_x),
        "sobel_y":      pack(sobel_y),
    }
