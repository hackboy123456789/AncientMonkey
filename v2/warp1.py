"""Hook timing: hand-made frames of the crash (old) -> frames on the new voice. Used by the scene and by the sound cues."""
import bisect
OLD_N = 149
A = [0, 27, 59, 70, 86, 110, 148]
B = [0, 27, 52, 66, 78, 98, 136]
def g(f):
    if f <= 0: return f
    if f >= A[-1]: return B[-1] + f - A[-1]
    i = bisect.bisect_right(A, f) - 1
    return B[i] + (f - A[i]) * (B[i + 1] - B[i]) / (A[i + 1] - A[i])
