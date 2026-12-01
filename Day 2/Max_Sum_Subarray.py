def maximum_sum_subarray(k, arr):
    window_sum = sum(arr[:k])
    max_sum = window_sum

    for i in range(k, len(arr)):
        window_sum += arr[i] - arr[i - k]
        max_sum = max(max_sum, window_sum)

    return max_sum

arr = [1, 100, 2, 3]
k = 2

print(maximum_sum_subarray(k, arr))