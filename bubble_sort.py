"""
冒泡排序实现
每次比较相邻元素，若顺序错误则交换，一轮后最大/最小元素会"冒泡"到一端。
"""


def bubble_sort(arr: list) -> list:
    """
    对列表进行原地冒泡排序（升序），并返回原列表引用。

    Args:
        arr: 待排序的数值列表

    Returns:
        排序后的同一列表
    """
    n = len(arr)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


if __name__ == "__main__":
    example = [2, 5, 1, -1, 4, 10, 8]
    print("排序前:", example)
    bubble_sort(example)
    print("排序后:", example)
    test_case = [
        [64, 34, 25, 12, 22, 11, 90],
        [2, 5, 1, -1, 4, 10, 8],
        [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        [10, 9, 8, 7, 6, 5, 4, 3, 2, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [10, 10, 10, 10, 10, 10, 10, 10, 10, 10],
        [10, 1, 10, 1, 10, 1, 10, 1, 10, 1],
    ]
    # 遍历每一个测试用例 case，用于对每组数据进行冒泡排序测试
    for case in test_case:
        print("排序前:", case)
        bubble_sort(case)
        print("排序后:", case)
