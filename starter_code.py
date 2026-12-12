"""Sorting algorithms and performance measurements."""

import json
import time
import tracemalloc
from pathlib import Path
import csv


def bubble_sort(arr):
    for end in range(len(arr) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if arr[i + 1] < arr[i]:
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
                swapped = True
        if not swapped:
            break
    return arr


def selection_sort(arr):
    for i in range(len(arr) - 1):
        smallest = i
        for j in range(i + 1, len(arr)):
            if arr[j] < arr[smallest]:
                smallest = j
        arr[i], arr[smallest] = arr[smallest], arr[i]
    return arr


def insertion_sort(arr):
    for i in range(1, len(arr)):
        value = arr[i]
        j = i
        while j and value < arr[j - 1]:
            arr[j] = arr[j - 1]
            j -= 1
        arr[j] = value
    return arr


def merge_sort(arr):
    if len(arr) < 2:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    i = j = 0
    for k in range(len(arr)):
        if j < len(right) and (i == len(left) or right[j] < left[i]):
            arr[k] = right[j]
            j += 1
        else:
            arr[k] = left[i]
            i += 1
    return arr


def heap_sort(arr):
    def sift_down(i, end):
        while 2 * i + 1 < end:
            child = 2 * i + 1
            if child + 1 < end and arr[child] < arr[child + 1]:
                child += 1
            if not arr[i] < arr[child]:
                break
            arr[i], arr[child] = arr[child], arr[i]
            i = child

    for i in range(len(arr) // 2 - 1, -1, -1):
        sift_down(i, len(arr))
    for end in range(len(arr) - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]
        sift_down(0, end)
    return arr


ALGORITHMS = {"Bubble Sort": bubble_sort, "Selection Sort": selection_sort,
              "Insertion Sort": insertion_sort, "Merge Sort": merge_sort,
              "Heap Sort": heap_sort}


class Product(dict):
    def __lt__(self, other):
        return self["price"] < other["price"]


def demonstrate_stability():
    products = [
        {"name": "Widget A", "price": 1999, "original_position": 0},
        {"name": "Gadget B", "price": 999, "original_position": 1},
        {"name": "Widget C", "price": 1999, "original_position": 2},
        {"name": "Tool D", "price": 999, "original_position": 3},
        {"name": "Widget E", "price": 1999, "original_position": 4},
    ]
    results = {}
    expected = sorted(products, key=lambda item: item["price"])
    for name, sort in ALGORITHMS.items():
        ordered = sort([Product(item) for item in products])
        print(name, [item["name"] for item in ordered])
        results[name] = "Stable" if ordered == expected else "Unstable"
    return results


def load_dataset(filename):
    """Load a dataset from JSON file."""
    with open(f"datasets/{filename}", "r") as f:
        return json.load(f)


def load_test_cases():
    """Load test cases for validation."""
    with open("datasets/test_cases.json", "r") as f:
        return json.load(f)


def test_sorting_correctness():
    """Test that sorting functions work correctly on small test cases."""
    print("="*70)
    print("TESTING SORTING CORRECTNESS")
    print("="*70 + "\n")
    
    test_cases = load_test_cases()
    
    test_names = ["small_random", "small_sorted", "small_reverse", "small_duplicates"]
    algorithms = ALGORITHMS
    
    for test_name in test_names:
        print(f"Test: {test_name}")
        print(f"  Input:    {test_cases[test_name]}")
        print(f"  Expected: {test_cases['expected_sorted'][test_name]}")
        print()
        
        for algo_name, algo_func in algorithms.items():
            try:
                result = algo_func(test_cases[test_name].copy())
                expected = test_cases['expected_sorted'][test_name]
                status = "✓ PASS" if result == expected else "✗ FAIL"
                print(f"    {algo_name:20s}: {result} {status}")
            except Exception as e:
                print(f"    {algo_name:20s}: ERROR - {str(e)}")
        
        print()


def benchmark_algorithm(algorithm, dataset_path, algorithm_name=None):
    """
    Benchmark a sorting algorithm on given data.
    
    Args:
        sort_func: The sorting function to test
        data: The dataset to sort (will be copied so original isn't modified)
    
    Returns:
        tuple: (execution_time_ms, peak_memory_kb)
    """
    # Copy data so we don't modify original
    if isinstance(dataset_path, (str, Path)):
        path = Path(dataset_path)
        with path.open() as source:
            if path.suffix == ".csv":
                rows = csv.reader(source)
                data = [int(row[0]) for row in rows if row and row[0].strip().lstrip("-").isdigit()]
            else:
                data = json.load(source)
    else:
        data = dataset_path
    data_copy = data.copy()
    
    # Start memory tracking
    tracemalloc.start()
    
    # Measure execution time
    start_time = time.perf_counter()
    result = algorithm(data_copy)
    end_time = time.perf_counter()
    
    # Get peak memory usage
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    assert result == sorted(data), algorithm_name or algorithm.__name__
    execution_time_ms = (end_time - start_time) * 1000
    peak_memory_kb = peak / 1024
    
    return execution_time_ms, peak_memory_kb


def benchmark_all_datasets():
    """Benchmark all sorting algorithms on all datasets."""
    print("\n" + "="*70)
    print("BENCHMARKING SORTING ALGORITHMS")
    print("="*70 + "\n")
    
    datasets = {
        "orders.json": ("Order Processing Queue", 50000, 5000),
        "products.json": ("Product Catalog", 100000, 5000),
        "inventory.json": ("Inventory Reconciliation", 25000, 5000),
        "activity_log.json": ("Customer Activity Log", 75000, 5000)
    }
    
    algorithms = ALGORITHMS
    
    for filename, (description, full_size, sample_size) in datasets.items():
        print(f"Dataset: {description} ({sample_size:,} element sample)")
        print("-" * 70)
        
        data = load_dataset(filename)
        # Use first sample_size elements for fair comparison
        data_sample = data[:sample_size]
        
        for algo_name, algo_func in algorithms.items():
            try:
                exec_time, memory = benchmark_algorithm(algo_func, data_sample)
                print(f"  {algo_name:20s}: {exec_time:8.2f} ms | {memory:8.2f} KB")
            except Exception as e:
                print(f"  {algo_name:20s}: ERROR - {str(e)}")
        
        print()


def analyze_stability():
    """Test and display which algorithms are stable."""
    print("="*70)
    print("STABILITY ANALYSIS")
    print("="*70 + "\n")
    
    print("Testing which algorithms preserve order of equal elements...\n")
    
    results = demonstrate_stability()
    
    for algo_name, stability in results.items():
        print(f"  {algo_name:20s}: {stability}")
    
    print()


if __name__ == "__main__":
    test_sorting_correctness()
    analyze_stability()
    benchmark_all_datasets()
