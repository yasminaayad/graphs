from collections import defaultdict, deque
import ast
import os
import tempfile


def get_path(parent, end):
    result = []
    while end is not None:
        result.append(end)
        end = parent[end]
    return result[::-1]


def word_ladder(start, end, words):
    buckets = defaultdict(list)
    for word in set(words) | {start, end}:
        if len(word) == len(start):
            for i in range(len(word)):
                buckets[word[:i] + "*" + word[i + 1:]].append(word)
    graph = defaultdict(set)
    for group in buckets.values():
        for a in group:
            graph[a].update(b for b in group if b != a)
    parent, q = {start: None}, deque([start])
    while q:
        u = q.popleft()
        if u == end:
            return get_path(parent, end)
        for v in graph[u]:
            if v not in parent:
                parent[v] = u
                q.append(v)
    return None


def solve_maze(text, mode="bfs"):
    grid = [list(row) for row in text.strip().splitlines()]
    start = end = None
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            if value == "S":
                start = (r, c)
            elif value == "E":
                end = (r, c)
    parent, q = {start: None}, deque([start])
    while q:
        u = q.popleft() if mode == "bfs" else q.pop()
        if u == end:
            result = get_path(parent, end)
            for r, c in result[1:-1]:
                grid[r][c] = "*"
            return result, "\n".join("".join(row) for row in grid)
        r, c = u
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            v = (r + dr, c + dc)
            x, y = v
            if (0 <= x < len(grid) and 0 <= y < len(grid[0])
                    and grid[x][y] != "#" and v not in parent):
                parent[v] = u
                q.append(v)
    return None, None


def course_order(graph):
    state, order, stack = {}, [], []

    def visit(u):
        state[u] = 1
        stack.append(u)
        for v in graph.get(u, []):
            if state.get(v, 0) == 1:
                return stack[stack.index(v):] + [v]
            if state.get(v, 0) == 0:
                cycle = visit(v)
                if cycle:
                    return cycle
        stack.pop()
        state[u] = 2
        order.insert(0, u)
        return None

    for u in graph:
        if state.get(u, 0) == 0:
            cycle = visit(u)
            if cycle:
                return None, cycle
    return order, None


def bfs_distances(graph, start):
    distance, parent, q = {start: 0}, {start: None}, deque([start])
    while q:
        u = q.popleft()
        for v in graph[u]:
            if v not in distance:
                distance[v] = distance[u] + 1
                parent[v] = u
                q.append(v)
    return distance, parent


def count_islands(grid):
    rows, cols = len(grid), len(grid[0])
    seen, sizes = set(), []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1 and (r, c) not in seen:
                stack, size = [(r, c)], 0
                seen.add((r, c))
                while stack:
                    x, y = stack.pop()
                    size += 1
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if (0 <= nx < rows and 0 <= ny < cols
                                and grid[nx][ny] == 1 and (nx, ny) not in seen):
                            seen.add((nx, ny))
                            stack.append((nx, ny))
                sizes.append(size)
    return len(sizes), max(sizes, default=0)


def scan_imports(folder):
    modules = {name[:-3] for name in os.listdir(folder) if name.endswith(".py")}
    graph = {name: [] for name in modules}
    for name in modules:
        with open(os.path.join(folder, name + ".py"), encoding="utf-8") as file:
            tree = ast.parse(file.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported = [item.name.split(".")[0] for item in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported = [node.module.split(".")[0]]
            else:
                imported = []
            graph[name].extend(x for x in imported if x in modules)
    return graph


def find_cycle(graph):
    state, stack = {}, []

    def visit(u):
        state[u] = 1
        stack.append(u)
        for v in graph.get(u, []):
            if state.get(v, 0) == 1:
                return stack[stack.index(v):] + [v]
            if state.get(v, 0) == 0:
                cycle = visit(v)
                if cycle:
                    return cycle
        stack.pop()
        state[u] = 2
        return None

    for u in graph:
        if state.get(u, 0) == 0:
            cycle = visit(u)
            if cycle:
                return cycle
    return None


def main():
    words = ["hot", "dot", "dog", "lot", "log", "cog"]
    print("1. Word Ladder:", word_ladder("hit", "cog", words))

    maze = "S..#\n##..\n...E"
    for mode in ("bfs", "dfs"):
        result, drawing = solve_maze(maze, mode)
        print(f"2. Maze {mode.upper()}: {len(result) - 1} moves")
        print(drawing)

    courses = {
        "Prog101": ["DataStruct"], "DataStruct": ["Algo"],
        "Math101": ["Math201"], "Math201": ["Algo"], "Algo": []
    }
    order, cycle = course_order(courses)
    print("3. Course Planner:", order if not cycle else cycle)

    friends = {
        "A": ["B", "E"], "B": ["A", "C"], "C": ["B", "D"],
        "D": ["C", "E"], "E": ["A", "D"]
    }
    distances, parents = bfs_distances(friends, "A")
    print("4. Degrees of Separation:", distances["D"], get_path(parents, "D"))

    grid = [[1, 1, 0, 0, 0], [1, 1, 0, 0, 0],
            [0, 0, 1, 0, 0], [0, 0, 0, 1, 1]]
    print("5. Island Counter:", count_islands(grid))

    with tempfile.TemporaryDirectory() as folder:
        samples = {
            "a.py": "import b\n", "b.py": "from c import value\n",
            "c.py": "import a\nvalue = 1\n"
        }
        for filename, content in samples.items():
            with open(os.path.join(folder, filename), "w", encoding="utf-8") as file:
                file.write(content)
        print("6. Dependency Cycle:", find_cycle(scan_imports(folder)))


if __name__ == "__main__":
    main()