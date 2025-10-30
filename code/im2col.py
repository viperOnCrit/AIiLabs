import numpy as np

def _pair(x):
    if isinstance(x, (tuple, list)) and len(x) == 2:
        return int(x[0]), int(x[1])
    return int(x), int(x)

def im2col(x, kH, kW, stride=1, padding=0, dilation=1):
    """TODO: Convert 2D convolution into matrix multiplication via columnization.
    Args:
        x: (C, H, W) input
        kH, kW: kernel height/width
        stride: int or (sH, sW)
        padding: int or (pH, pW)
        dilation: int or (dH, dW)
    Returns:
        cols: (C*kH*kW, outH*outW)
    Steps to implement:
      1) Parse stride/padding/dilation with _pair (provided).
      2) Compute effective kernel size with dilation.
      3) Compute out spatial dims (H_out, W_out) and pad the input.
      4) Extract each sliding window into a column and stack.
    """
    # Parse pairs
    sH, sW = _pair(stride)
    pH, pW = _pair(padding)
    dH, dW = _pair(dilation)

    x = np.asarray(x)
    if x.ndim != 3:
        raise ValueError("x must have shape (C, H, W)")
    C, H, W = x.shape

    # Effective kernel size when dilation is applied
    kH_eff = dH * (int(kH) - 1) + 1
    kW_eff = dW * (int(kW) - 1) + 1

    # Output spatial dimensions
    outH = (H + 2 * pH - kH_eff) // sH + 1
    outW = (W + 2 * pW - kW_eff) // sW + 1
    if outH <= 0 or outW <= 0:
        raise ValueError("Calculated output dimensions are non-positive; check kernel/stride/padding/dilation")

    # Pad input
    pad_width = ((0, 0), (pH, pH), (pW, pW))
    x_padded = np.pad(x, pad_width=pad_width, mode='constant', constant_values=0)

    # Prepare output columns: (C * kH * kW, outH * outW)
    cols = np.empty((C * int(kH) * int(kW), outH * outW), dtype=x.dtype)

    col_idx = 0
    for i in range(int(kH)):
        i_offset = i * dH
        i_max = i_offset + sH * outH
        for j in range(int(kW)):
            j_offset = j * dW
            j_max = j_offset + sW * outW
            # Extract patches for this kernel location using slicing with step=stride
            patch = x_padded[:, i_offset:i_max:sH, j_offset:j_max:sW]
            # patch shape should be (C, outH, outW)
            if patch.shape[1] != outH or patch.shape[2] != outW:
                # This should not happen if outH/outW computed correctly, but guard anyway
                raise RuntimeError("Patch shape mismatch: got %s expected (%d,%d)" % (patch.shape, outH, outW))
            cols[col_idx:col_idx + C, :] = patch.reshape(C, -1)
            col_idx += C

    return cols
