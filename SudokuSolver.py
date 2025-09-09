# SudokuSolver.py

class SudokuSolver:
    def __init__(self, board):
        """Khởi tạo SudokuSolver với bảng đầu vào."""
        self.board = [row[:] for row in board]
        self.backtrack_count = 0
        self.domains = self._get_initial_domains()

    # --- Các hàm trợ giúp chung ---

    def _get_initial_domains(self):
        """Khởi tạo miền giá trị cho tất cả các ô trống."""
        domains = {}
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    domains[(r, c)] = self._get_possible_values(r, c)
        return domains

    def _get_possible_values(self, row, col):
        """Trả về danh sách các giá trị hợp lệ cho một ô."""
        possible_values = set(range(1, 10))

        for i in range(9):
            if self.board[row][i] in possible_values:
                possible_values.remove(self.board[row][i])
            if self.board[i][col] in possible_values:
                possible_values.remove(self.board[i][col])

        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if self.board[r][c] in possible_values:
                    possible_values.remove(self.board[r][c])

        return list(possible_values)

    def _is_valid(self, row, col, num):
        """Kiểm tra xem num có hợp lệ khi đặt vào ô (row, col) không."""
        for i in range(9):
            if self.board[row][i] == num or self.board[i][col] == num:
                return False

        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if self.board[i][j] == num:
                    return False
        return True

    def _find_empty(self):
        """Tìm ô trống đầu tiên (giá trị 0)."""
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    return (i, j)
        return None

    def _select_unassigned_variable_mrv(self):
        """Chọn ô trống có ít giá trị khả dĩ nhất (MRV)."""
        min_values = float('inf')
        best_cell = None
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    num_values = len(self.domains[(r, c)])
                    if num_values < min_values:
                        min_values = num_values
                        best_cell = (r, c)
        return best_cell

    def _get_neighbors(self, row, col):
        """Lấy danh sách tọa độ các ô láng giềng chưa được gán."""
        neighbors = []
        for i in range(9):
            if self.board[row][i] == 0 and (row, i) not in neighbors:
                neighbors.append((row, i))
            if self.board[i][col] == 0 and (i, col) not in neighbors:
                neighbors.append((i, col))

        box_row = (row // 3) * 3
        box_col = (col // 3) * 3
        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if self.board[r][c] == 0 and (r, c) not in neighbors:
                    neighbors.append((r, c))

        if (row, col) in neighbors:
            neighbors.remove((row, col))

        return neighbors

    def _order_domain_values_lcv(self, row, col):
        """Sắp xếp các giá trị trong miền theo thứ tự LCV."""
        possible_values = self.domains.get((row, col), [])
        neighbors = self._get_neighbors(row, col)

        lcv_scores = {}
        for num in possible_values:
            score = 0
            for neighbor_row, neighbor_col in neighbors:
                if num in self.domains.get((neighbor_row, neighbor_col), []):
                    score += 1
            lcv_scores[num] = score

        sorted_values = sorted(possible_values, key=lambda num: lcv_scores[num])
        return sorted_values

    # --- Các phương thức giải thuật toán ---

    def solve_basic(self):
        """Giải Sudoku bằng thuật toán backtracking cơ bản."""
        find = self._find_empty()
        if not find:
            return True
        else:
            row, col = find

        for num in range(1, 10):
            if self._is_valid(row, col, num):
                self.board[row][col] = num
                if self.solve_basic():
                    return True

                self.board[row][col] = 0
                self.backtrack_count += 1
        return False

    def solve_mrv(self):
        """Giải Sudoku bằng Backtracking + MRV."""
        find = self._select_unassigned_variable_mrv()
        if not find:
            return True
        else:
            row, col = find

        for num in self.domains.get((row, col), []):
            if self._is_valid(row, col, num):
                self.board[row][col] = num
                if self.solve_mrv():
                    return True
                self.board[row][col] = 0
                self.backtrack_count += 1
        return False

    def solve_mrv_lcv(self):
        """Giải Sudoku bằng Backtracking + MRV + LCV."""
        find = self._select_unassigned_variable_mrv()
        if not find:
            return True
        else:
            row, col = find

        sorted_values = self._order_domain_values_lcv(row, col)

        for num in sorted_values:
            if self._is_valid(row, col, num):
                self.board[row][col] = num
                if self.solve_mrv_lcv():
                    return True
                self.board[row][col] = 0
                self.backtrack_count += 1
        return False

    def solve_fc(self):
        """Giải Sudoku bằng Backtracking + MRV + LCV + Forward Checking."""
        find = self._select_unassigned_variable_mrv()
        if not find:
            return True
        else:
            row, col = find

        sorted_values = self._order_domain_values_lcv(row, col)

        for num in sorted_values:
            if self._is_valid(row, col, num):
                self.board[row][col] = num

                removed_values = {}
                valid_state = True

                for r_n, c_n in self._get_neighbors(row, col):
                    if num in self.domains.get((r_n, c_n), []):
                        self.domains[(r_n, c_n)].remove(num)
                        removed_values[(r_n, c_n)] = num
                        if not self.domains[(r_n, c_n)]:
                            valid_state = False
                            break

                if valid_state:
                    if self.solve_fc():
                        return True

                self.board[row][col] = 0
                for r_back, c_back in removed_values:
                    self.domains.get((r_back, c_back), []).append(removed_values[(r_back, c_back)])

                self.backtrack_count += 1

        return False

    def solve_ac3(self):
        """Giải Sudoku bằng Backtracking + MRV + LCV + FC + AC-3."""
        queue = []
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    for neighbor in self._get_neighbors(r, c):
                        queue.append(((r, c), neighbor))

        if not self._ac3(queue):
            return False

        find = self._select_unassigned_variable_mrv()
        if not find:
            return True

        row, col = find
        sorted_values = self._order_domain_values_lcv(row, col)

        for num in sorted_values:
            if num in self.domains.get((row, col), []):
                self.board[row][col] = num
                removed_values = {}
                original_domains = {pos: self.domains[pos][:] for pos in self.domains}

                for r_n, c_n in self._get_neighbors(row, col):
                    if num in self.domains.get((r_n, c_n), []):
                        self.domains[(r_n, c_n)].remove(num)

                if self._ac3_recursive():
                    if self.solve_ac3():
                        return True

                self.board[row][col] = 0
                self.domains = original_domains
                self.backtrack_count += 1
        return False

    def _ac3_recursive(self):
        """Hàm trợ giúp cho AC-3 để kiểm tra tính nhất quán sau khi gán giá trị."""
        queue = []
        for r_n, c_n in self.domains:
            for neighbor in self._get_neighbors(r_n, c_n):
                queue.append(((r_n, c_n), neighbor))
        return self._ac3(queue)

    def _ac3(self, queue):
        """Thực hiện thuật toán AC-3."""
        while queue:
            (xi, xj) = queue.pop(0)
            if self._revise(xi, xj):
                if not self.domains.get(xi):
                    return False
                for xk in self._get_neighbors(xi[0], xi[1]):
                    if xk != xj:
                        queue.append((xk, xi))
        return True

    def _revise(self, xi, xj):
        """Kiểm tra và loại bỏ các giá trị không nhất quán."""
        revised = False
        domain_xi = self.domains.get(xi, [])
        domain_xj = self.domains.get(xj, [])

        new_domain_xi = []
        for x in domain_xi:
            if any(x != y for y in domain_xj):
                new_domain_xi.append(x)
            else:
                revised = True

        self.domains[xi] = new_domain_xi
        return revised