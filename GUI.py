# GUI.py

import tkinter as tk
import time
import threading
from SudokuSolver import SudokuSolver


class SudokuGUI:
    def __init__(self, master, initial_board):
        self.master = master
        master.title("Sudoku Solver")

        self.initial_board = [row[:] for row in initial_board]
        self.current_board = self.initial_board

        self.board_frame = tk.Frame(master, borderwidth=2, relief="solid")
        self.board_frame.pack(padx=10, pady=10)

        self.cells = {}
        for block_row in range(3):
            for block_col in range(3):
                block_frame = tk.Frame(
                    self.board_frame,
                    borderwidth=2,
                    relief="solid",
                    highlightbackground="black" if (block_row + block_col) % 2 == 0 else "white"
                )
                block_frame.grid(row=block_row, column=block_col, padx=0, pady=0, ipadx=0, ipady=0)

                for row_in_block in range(3):
                    for col_in_block in range(3):
                        row = block_row * 3 + row_in_block
                        col = block_col * 3 + col_in_block

                        cell = tk.Entry(
                            block_frame,
                            width=2,
                            font=('Arial', 24),
                            justify='center',
                            relief='solid',
                            borderwidth=1,
                            highlightbackground='black'
                        )
                        cell.grid(row=row_in_block, column=col_in_block, padx=0, pady=0, ipadx=0, ipady=0)
                        self.cells[(row, col)] = cell

        button_frame = tk.Frame(master)
        button_frame.pack(pady=5)

        self.algorithms = {
            "Backtracking Thuần": "solve_basic",
            "Backtracking + MRV": "solve_mrv",
            "Backtracking + MRV + LCV": "solve_mrv_lcv",
            "Backtracking + MRV + LCV + Forward Checking": "solve_fc",
            "Backtracking + MRV + LCV + FC + AC-3": "solve_ac3"
        }

        self.algo_variable = tk.StringVar(master)
        self.algo_variable.set(list(self.algorithms.keys())[0])

        algo_menu = tk.OptionMenu(button_frame, self.algo_variable, *self.algorithms.keys())
        algo_menu.pack(side=tk.LEFT, padx=5)

        self.solve_button = tk.Button(button_frame, text="Giải", command=self.run_solver_in_thread)
        self.solve_button.pack(side=tk.LEFT, padx=5)

        self.new_button = tk.Button(button_frame, text="Mới", command=self.new_board)
        self.new_button.pack(side=tk.LEFT, padx=5)

        self.result_label = tk.Label(master, text="", font=('Arial', 12))
        self.result_label.pack(pady=10)

        self.load_board(self.initial_board)

    def load_board(self, board):
        for row in range(9):
            for col in range(9):
                self.cells[(row, col)].config(state='normal', background='white')
                self.cells[(row, col)].delete(0, tk.END)
                if board[row][col] != 0:
                    self.cells[(row, col)].insert(0, str(board[row][col]))
                    self.cells[(row, col)].config(state='readonly', readonlybackground='lightgray')

    def get_board_from_gui(self):
        board = [[0 for _ in range(9)] for _ in range(9)]
        for row in range(9):
            for col in range(9):
                val = self.cells[(row, col)].get()
                if val.isdigit():
                    board[row][col] = int(val)
        return board

    def update_gui_with_solution(self, solved_board):
        for row in range(9):
            for col in range(9):
                self.cells[(row, col)].delete(0, tk.END)
                self.cells[(row, col)].insert(0, str(solved_board[row][col]))

    def run_solver_in_thread(self):
        self.result_label.config(text="Đang giải, vui lòng chờ...")
        self.toggle_buttons(state='disabled')
        self.current_board = self.get_board_from_gui()
        solver_thread = threading.Thread(target=self.solve_and_benchmark)
        solver_thread.start()

    def solve_and_benchmark(self):
        solver = SudokuSolver(self.current_board)
        start_time = time.time()

        selected_algo_name = self.algo_variable.get()
        method_name = self.algorithms[selected_algo_name]
        solve_method = getattr(solver, method_name)

        is_solved = solve_method()

        if is_solved:
            end_time = time.time()
            self.master.after(0, self.update_gui_with_solution, solver.board)
            self.master.after(0, self.result_label.config, {
                'text': f"{selected_algo_name}: Đã giải xong trong {end_time - start_time:.4f}s với {solver.backtrack_count} lần backtrack."})
            print("--- Kết quả Giải & Đo lường ---")
            print(f"Thuật toán: {selected_algo_name}")
            print(f"Thời gian giải: {end_time - start_time:.4f} giây")
            print(f"Số lần backtrack: {solver.backtrack_count}")
            print("-" * 30)
        else:
            self.master.after(0, self.result_label.config, {'text': "Không tìm thấy lời giải."})
            print("Không tìm thấy lời giải.")

        self.master.after(0, self.toggle_buttons, 'normal')

    def toggle_buttons(self, state):
        self.solve_button.config(state=state)
        self.new_button.config(state=state)

    def new_board(self):
        self.current_board = self.initial_board
        self.load_board(self.initial_board)
        self.result_label.config(text="")