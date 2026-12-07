# Shuttle Stop Priority Sorter (Merge Sort)

## Chosen Problem
Campus shuttle dispatchers need to prioritize which shuttle stop requires immediate service based on current passenger demand. This app ranks shuttle stops by **crowd count** (highest to lowest) and recommends the highest-priority next stop so dispatchers can allocate shuttles efficiently.

## Chosen Algorithm: Merge Sort
**Merge Sort** was chosen because:
- It guarantees **$O(n \log n)$** time complexity across best, average, and worst cases, keeping ranking predictable as more stops are added.
- It is a **stable sorting algorithm**: when two stops have the exact same crowd count (`left_count >= right_count`), Merge Sort preserves their original input order, ensuring stops reported earlier keep priority on ties.
- **Preconditions & Validation:** Merge Sort does not require pre-sorted input, making it ideal for live, unordered shuttle reports. The app enforces input preconditions before sorting by verifying each non-empty line follows `Stop Name, Wait Time (min), Crowd Count` with numeric values and at least one valid stop.
- **Simulation Output:** During the simulation, the user sees the top recommended stop, a ranked summary table, and a step-by-step trace showing every recursive **Split**, **Base case**, **Compare** decision (including tie-stability notes), and **Merged result**.

## Demo
![Sample Run Demo](test1_sample.png)

## Problem Breakdown & Computational Thinking

```mermaid
flowchart TD
    A[User enters shuttle stops in Gradio UI] --> B{Validate input format & types}
    B -- Invalid / Empty --> C[Display clear error message]
    B -- Valid list of stops --> D{List length <= 1?}
    D -- Yes --> E[Base case: return single stop & log trace]
    D -- No --> F[Split list into Left and Right halves]
    F --> G[Recursively Merge Sort Left half]
    F --> H[Recursively Merge Sort Right half]
    G --> I[Merge halves descending by crowd_count]
    H --> I
    I --> J[Display Recommended Stop, Ranked Table & Trace]
