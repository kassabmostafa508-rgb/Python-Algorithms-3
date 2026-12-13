"""
k-way Merge
دمج k ملف مرتّب في ملف واحد مرتّب باستخدام min-heap بتعقيد O(n log k)
(n = إجمالي الأرقام، k = عدد الملفات).

الفكرة:
  - نضع في الـ heap أول رقم من كل ملف مع رقم الملف: (القيمة, رقم الملف).
  - نسحب الأصغر (heappop)، نكتبه في الإخراج، ثم نضيف الرقم التالي من نفس الملف.
  - حجم الـ heap لا يتعدى k، فكل عملية تكلّف O(log k) والذاكرة O(k).

نقدّم نسختين:
  1) kway_merge_heap     : min-heap مكتوب يدويًا بـ heappush / heappop
  2) kway_merge_builtin  : نفس الشيء بـ heapq.merge الجاهزة

الاستخدام:
    python kway_merge.py                          # تجربة تلقائية
    python kway_merge.py a.txt b.txt c.txt -o out.txt
"""

import argparse
import heapq
import os
import random
import tempfile
import time


def read_ints(f):
    """يقرأ ملفًا مفتوحًا ويعيد أرقامه واحدًا واحدًا (يتجاهل الأسطر الفارغة)."""
    for line in f:
        line = line.strip()
        if line:
            yield int(line)


def kway_merge_heap(iterators):
    """
    دمج k iterators مرتّبة بـ min-heap يدوي.
    يعيد generator للقيم بترتيب تصاعدي.
    """
    heap = []
    for idx, it in enumerate(iterators):
        first = next(it, None)
        if first is not None:
            # (القيمة, رقم الملف): رقم الملف يكسر التعادل ويحافظ على ثبات الترتيب
            heap.append((first, idx))
    heapq.heapify(heap)                        # O(k)

    while heap:
        value, idx = heapq.heappop(heap)       # O(log k)
        yield value
        nxt = next(iterators[idx], None)
        if nxt is not None:
            heapq.heappush(heap, (nxt, idx))   # O(log k)


def kway_merge_builtin(iterators):
    """نفس النتيجة باستخدام heapq.merge."""
    return heapq.merge(*iterators)


def merge_files(paths, out_path, method=kway_merge_heap):
    """يدمج ملفات مرتّبة (رقم في كل سطر) في out_path. يعيد عدد الأرقام المكتوبة."""
    files = [open(p) for p in paths]
    count = 0
    try:
        iterators = [read_ints(f) for f in files]
        with open(out_path, "w") as out:
            for value in method(iterators):
                out.write(f"{value}\n")
                count += 1
    finally:
        for f in files:
            f.close()
    return count


def is_sorted_file(path):
    with open(path) as f:
        prev = None
        for x in read_ints(f):
            if prev is not None and x < prev:
                return False
            prev = x
    return True


def demo(k=10, per_file=20_000):
    """ننشئ k ملف مرتّب عشوائيًا، وندمجهم بالنسختين، ونتحقق من النتيجة."""
    with tempfile.TemporaryDirectory() as d:
        paths, all_numbers = [], []
        for i in range(k):
            nums = sorted(random.randint(0, 10**6) for _ in range(per_file))
            all_numbers.extend(nums)
            p = os.path.join(d, f"sorted_{i}.txt")
            with open(p, "w") as f:
                f.writelines(f"{n}\n" for n in nums)
            paths.append(p)

        expected = sorted(all_numbers)
        print(f"k = {k} ملف، كل ملف {per_file} رقم، المجموع n = {len(expected)}\n")

        for name, method in [("heap يدوي", kway_merge_heap),
                             ("heapq.merge", kway_merge_builtin)]:
            out = os.path.join(d, "merged.txt")
            t0 = time.perf_counter()
            count = merge_files(paths, out, method)
            dt = time.perf_counter() - t0
            with open(out) as f:
                same = list(read_ints(f)) == expected
            print(f"{name:<12}: {count} رقم | مرتّب={is_sorted_file(out)} | "
                  f"يطابق sorted()={same} | {dt:.3f}s")

        # مثال صغير للتوضيح
        print("\nمثال صغير:")
        small = [[1, 4, 7], [2, 5, 8], [0, 3, 6, 9]]
        print("المدخلات:", small)
        print("الناتج  :", list(kway_merge_heap([iter(s) for s in small])))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="k-way merge of sorted files")
    parser.add_argument("files", nargs="*", help="ملفات مرتّبة (رقم في كل سطر)")
    parser.add_argument("-o", "--output", default="merged.txt", help="ملف الإخراج")
    parser.add_argument("--builtin", action="store_true", help="استخدم heapq.merge بدل النسخة اليدوية")
    args = parser.parse_args()

    if args.files:
        method = kway_merge_builtin if args.builtin else kway_merge_heap
        n = merge_files(args.files, args.output, method)
        print(f"تم دمج {len(args.files)} ملف ({n} رقم) -> {args.output}")
    else:
        demo()
