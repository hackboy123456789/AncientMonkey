"""Hook timing: maps the hand-animated frames of b1_drop (made for the first voice, 208 frames) to the current voice (174)."""
import bisect
OLD_N = 208
A = [0, 31, 59, 72, 85, 91, 109, 114, 131, 144, 163, 187, 207]
B = [0, 31, 51, 63, 73, 79, 97, 101, 115, 125, 139, 156, 173]
def g(f):
    if f <= 0: return f
    if f >= A[-1]: return B[-1] + f - A[-1]
    i = bisect.bisect_right(A, f) - 1
    return B[i] + (f - A[i]) * (B[i + 1] - B[i]) / (A[i + 1] - A[i])
