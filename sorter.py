from typing import Dict, List, Tuple


StopItem = Dict[str, object]


def parse_stops(raw_text: str) -> Tuple[List[StopItem], str]:
    """Parse multiline 'stop_name, crowd_count' text into validated stop dicts.

    Returns:
        (stops, error_message): error_message is empty when valid.
    """
    if not raw_text or not raw_text.strip():
        return [], "Please enter at least one shuttle stop in the format: Stop Name, Crowd Count"

    stops: List[StopItem] = []
    lines = raw_text.strip().splitlines()

    for line_num, raw_line in enumerate(lines, start=1):
        line = raw_line.strip()
        # Skip blank lines so extra empty lines don't trip up valid input
        if not line:
            continue

        if "," not in line:
            return [], f"Line {line_num} is missing a comma. Use: Stop Name, Crowd Count (e.g., Union Bus Terminal, 24)"

        stop_name, count_str = line.rsplit(",", 1)
        stop_name = stop_name.strip()
        count_str = count_str.strip()

        if not stop_name:
            return [], f"Line {line_num} is missing a stop name before the comma."

        # Reject booleans or non-integer strings cleanly
        if not count_str.isdigit():
            return [], f"Line {line_num} ('{stop_name}') has an invalid crowd count '{count_str}'. Enter a whole number >= 0."

        crowd_count = int(count_str)
        stops.append({"stop_name": stop_name, "crowd_count": crowd_count})

    if not stops:
        return [], "No valid shuttle stops found. Enter at least one stop like: Biosciences, 18"

    return stops, ""


def _format_stops(items: List[StopItem]) -> str:
    """Format a list of stop dicts cleanly for step logs."""
    return "[" + ", ".join(f"{item['stop_name']} ({item['crowd_count']})" for item in items) + "]"


def merge_sort_stops(stops: List[StopItem]) -> Tuple[List[StopItem], List[str]]:
    """Sort shuttle stops by crowd_count (descending) using custom Merge Sort.

    Does not use Python's built-in sorted() or list.sort().
    Returns:
        (sorted_stops, step_logs)
    """
    steps: List[str] = []

    def _merge(left: List[StopItem], right: List[StopItem], depth: int) -> List[StopItem]:
        merged: List[StopItem] = []
        i = 0
        j = 0
        indent = "  " * depth

        steps.append(
            f"{indent}Merging Left {_format_stops(left)} and Right {_format_stops(right)}"
        )

        # Compare front elements of left and right halves (higher crowd_count first)
        while i < len(left) and j < len(right):
            left_item = left[i]
            right_item = right[j]
            left_count = int(left_item["crowd_count"])
            right_count = int(right_item["crowd_count"])

            if left_count >= right_count:
                merged.append(left_item)
                steps.append(
                    f"{indent}  Compare {left_item['stop_name']} ({left_count}) vs "
                    f"{right_item['stop_name']} ({right_count}) -> Pick {left_item['stop_name']} "
                    f"(>= keeps tie stability)"
                )
                i += 1
            else:
                merged.append(right_item)
                steps.append(
                    f"{indent}  Compare {left_item['stop_name']} ({left_count}) vs "
                    f"{right_item['stop_name']} ({right_count}) -> Pick {right_item['stop_name']}"
                )
                j += 1

        # Append any remaining items from the left sublist
        while i < len(left):
            merged.append(left[i])
            steps.append(
                f"{indent}  Append remaining left stop {left[i]['stop_name']} ({left[i]['crowd_count']})"
            )
            i += 1

        # Append any remaining items from the right sublist
        while j < len(right):
            merged.append(right[j])
            steps.append(
                f"{indent}  Append remaining right stop {right[j]['stop_name']} ({right[j]['crowd_count']})"
            )
            j += 1

        steps.append(f"{indent}Merged result: {_format_stops(merged)}")
        return merged

    def _sort(items: List[StopItem], depth: int) -> List[StopItem]:
        # Base case: lists of size 0 or 1 are already sorted
        if len(items) <= 1:
            if len(items) == 1:
                steps.append(
                    f"{'  ' * depth}Base case (size 1): {_format_stops(items)}"
                )
            return items

        mid = len(items) // 2
        left_half = items[:mid]
        right_half = items[mid:]

        steps.append(
            f"{'  ' * depth}Split {_format_stops(items)} -> "
            f"Left {_format_stops(left_half)} | Right {_format_stops(right_half)}"
        )

        sorted_left = _sort(left_half, depth + 1)
        sorted_right = _sort(right_half, depth + 1)
        return _merge(sorted_left, sorted_right, depth)

    if len(stops) == 0:
        return [], ["No stops to sort."]

    if len(stops) == 1:
        steps.append(f"Only one stop provided: {_format_stops(stops)} (already ranked #1).")
        return [stops[0]], steps

    sorted_result = _sort(list(stops), 0)
    return sorted_result, steps