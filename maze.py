from tkinter import Tk, BOTH, Canvas
import time
import random

class Window():
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.__root = Tk()
        self.__root.title = ("Window")
        self.canvas = Canvas(self.__root, width=self.width, height=self.height, bg="white")
        self.canvas.pack(fill=BOTH, expand=True)
        self.running = False

    def draw_line(self, line, color):
        line.draw(self.canvas, color)

    def redraw(self):
        self.__root.update_idletasks()
        self.__root.update()

    def wait_for_close(self):
        self.running = True
        while self.running:
            self.redraw()

    def close(self):
        self.running = False
        self.__root.protocol("WM_DELETE_WINDOW", self.close)


class Point():
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f'x: {self.x}, y: {self.y}'


class Line():
    def __init__(self, start, end):
        self.start = start
        self.end = end

    def draw(self, canvas, color):
        canvas.create_line(self.start.x, self.start.y, self.end.x, self.end.y, fill=color, width=2)

    def __str__(self):
        return f'start: {self.start}, end: {self.end}'


class Cell:
    def __init__(self, visited, win=None):
        self.has_left_wall = True
        self.has_right_wall = True
        self.has_top_wall = True
        self.has_bottom_wall = True
        self.__x1 = -1.0
        self.__x2 = -1.0
        self.__y1 = -1.0
        self.__y2 = -1.0
        self.visited = visited
        self.__win = win

    def draw(self, p1, p2):
        self.__x1 = p1.x
        self.__y1 = p1.y
        self.__x2 = p2.x
        self.__y2 = p2.y
        Left = Line(Point(p1.x, p1.y), Point(p1.x, p2.y))
        Right = Line(Point(p2.x, p1.y), Point(p2.x, p2.y))
        Top = Line(Point(p1.x, p1.y), Point(p2.x, p1.y))
        Bottom = Line(Point(p1.x, p2.y), Point(p2.x, p2.y))
        if self.__win:
            if self.has_left_wall:
                self.__win.draw_line(Left, "black")
            else:
                self.__win.draw_line(Left, "white")
            if self.has_right_wall:
                self.__win.draw_line(Right, "black")
            else:
                self.__win.draw_line(Right, "white")
            if self.has_top_wall:
                self.__win.draw_line(Top, "black")
            else:
                self.__win.draw_line(Top, "white")
            if self.has_bottom_wall:
                self.__win.draw_line(Bottom, "black")
            else:
                self.__win.draw_line(Bottom, "white")

    def draw_move(self, to_cell: "Cell", undo: bool = False) -> None:
        if undo:
            color = "gray"
        else:
            color = "red"
        if self.__win:
            width1 = (self.__x2 - self.__x1)/2
            height1 = (self.__y2 - self.__y1)/2
            width2 = (to_cell.__x2 - to_cell.__x1)/2
            height2 = (to_cell.__y2 - to_cell.__y1)/2
            p1 = Point(self.__x1 + width1, self.__y1 + height1)
            p2 = Point(to_cell.__x1 + width2, to_cell.__y1 + height2)
            l = Line(p1, p2)
            self.__win.draw_line(l, color)


class Maze():
    def __init__(self, x1, y1, num_rows, num_cols, cell_size_x, cell_size_y, win=None, seed=None):
        self.x1 = x1
        self.y1 = y1
        self.num_rows = num_rows
        self.num_cols = num_cols
        self.cell_size_x = cell_size_x
        self.cell_size_y = cell_size_y
        self.win = win
        self.__cells = []
        self.__create_cells()
        self.seed = seed
        if self.seed:
            rand = random.seed(self.seed)

    def __create_cells(self):
        for col in range(self.num_cols):
            cols = []
            for row in range(self.num_rows):
                cols.append(Cell(False, self.win))
            self.__cells.append(cols)
        for col in range(self.num_cols):
            for row in range(self.num_rows):
                self.__draw_cell(col, row)
        self.__break_entrance_and_exit()
        self.__break_walls_r(0, 0)
        self.__reset_cells_visited()

    def __draw_cell(self, col, row):
        col1 = self.x1 + col * self.cell_size_x
        col2 = col1 + self.cell_size_x
        row1 = self.y1 + row * self.cell_size_y
        row2 = row1 + self.cell_size_y
        self.__cells[col][row].draw(Point(col1, row1), Point(col2, row2))
        self.__animate()

    def __animate(self):
        if self.win:
            self.win.redraw()
        time.sleep(0.075)

    def __break_entrance_and_exit(self):
        self.__cells[0][0].has_top_wall = False
        self.__draw_cell(0, 0)
        self.__cells[self.num_cols - 1][self.num_rows - 1].has_bottom_wall = False
        self.__draw_cell(self.num_cols - 1, self.num_rows - 1)

    def __reset_cells_visited(self):
        for col in range(self.num_cols):
            for row in range(self.num_rows):
                self.__cells[col][row].visited = False
    
    def __break_walls_r(self, col, row):
        self.__cells[col][row].visited = True
        while True:
            candidate_cells = []
            if col == 0 and row == 0:  # top/left
                if not self.__cells[col + 1][row].visited:
                    candidate_cells.append((col + 1, row))
                if not self.__cells[col][row + 1].visited:
                    candidate_cells.append((col, row + 1))
            elif col == self.num_cols - 1 and row == 0:  # top/right
                if not self.__cells[col - 1][row].visited:
                    candidate_cells.append((col - 1, row))
                if not self.__cells[col][row + 1].visited:
                    candidate_cells.append((col, row + 1))
            elif col == 0 and row == self.num_rows - 1:  # bottom/left
                if not self.__cells[col][row - 1].visited:
                    candidate_cells.append((col, row - 1))
                if not self.__cells[col + 1][row].visited:
                    candidate_cells.append((col + 1, row))
            elif col == self.num_cols - 1 and row == self.num_rows - 1:  # bottom/right
                if not self.__cells[col - 1][row].visited:
                    candidate_cells.append((col - 1, row))
                if not self.__cells[col][row - 1].visited:
                    candidate_cells.append((col, row - 1))
            elif col == 0 and row > 0 and row < self.num_rows - 1:  # left side
                if not self.__cells[col][row - 1].visited:
                    candidate_cells.append((col, row - 1))
                if not self.__cells[col + 1][row].visited:
                    candidate_cells.append((col + 1, row))
                if not self.__cells[col][row + 1].visited:
                    candidate_cells.append((col, row + 1))
            elif col > 0 and col < self.num_cols - 1 and row == 0:  # top
                if not self.__cells[col - 1][row].visited:
                    candidate_cells.append((col - 1, row))
                if not self.__cells[col + 1][row].visited:
                    candidate_cells.append((col + 1, row))
                if not self.__cells[col][row + 1].visited:
                    candidate_cells.append((col, row + 1))
            elif col == self.num_cols - 1 and row > 0 and row < self.num_rows - 1:  # right side
                if not self.__cells[col][row - 1].visited:
                    candidate_cells.append((col, row - 1))
                if not self.__cells[col - 1][row].visited:
                    candidate_cells.append((col - 1, row))
                if not self.__cells[col][row + 1].visited:
                    candidate_cells.append((col, row + 1))
            elif col > 0 and col < self.num_cols - 1 and row == self.num_rows - 1:  # bottom
                if not self.__cells[col - 1][row].visited:
                    candidate_cells.append((col - 1, row))
                if not self.__cells[col][row - 1].visited:
                    candidate_cells.append((col, row - 1))
                if not self.__cells[col + 1][row].visited:
                    candidate_cells.append((col + 1, row))
            else:  # middle
                if not self.__cells[col - 1][row].visited:
                    candidate_cells.append((col - 1, row))
                if not self.__cells[col][row - 1].visited:
                    candidate_cells.append((col, row - 1))
                if not self.__cells[col + 1][row].visited:
                    candidate_cells.append((col + 1, row))
                if not self.__cells[col][row + 1].visited:
                    candidate_cells.append((col, row + 1))
            if not candidate_cells:
                self.__draw_cell(col, row)
                return
            cell = random.choice(candidate_cells)
            if cell[0] < col:
                self.__cells[col][row].has_left_wall = False
                self.__cells[col - 1][row].has_right_wall = False
            elif cell[1] < row:
                self.__cells[col][row].has_top_wall = False
                self.__cells[col][row - 1].has_bottom_wall = False
            elif cell[0] > col:
                self.__cells[col][row].has_right_wall = False
                self.__cells[col + 1][row].has_left_wall = False
            else:
                self.__cells[col][row].has_bottom_wall = False
                self.__cells[col][row + 1].has_top_wall = False
            self.__break_walls_r(*cell)
        self.__reset_cells_visited()

    def __solve_r(self, col, row):
        self.__animate()
        self.__cells[col][row].visited = True
        if col == self.num_cols - 1 and row == self.num_rows - 1:
            return True
        if col == 0 and row == 0:  # top/left
            if not self.__cells[col][row].has_right_wall and not self.__cells[col + 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col + 1][row])
                if self.__solve_r(col + 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col + 1][row], True)
            if not self.__cells[col][row].has_bottom_wall and not self.__cells[col][row + 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row + 1])
                if self.__solve_r(col, row + 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row + 1], True)
        if col == self.num_cols - 1 and row == 0:  # top/right
            if not self.__cells[col][row].has_left_wall and not self.__cells[col - 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col - 1][row])
                if self.__solve_r(col - 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col - 1][row])
            if not self.__cells[col][row].has_bottom_wall and not self.__cells[col][row + 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row + 1])
                if self.__solve_r(col, row + 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row + 1], True)
        if col == 0 and row == self.num_rows - 1:  # bottom/left
            if not self.__cells[col][row].has_top_wall and not self.__cells[col][row - 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row - 1])
                if self.__solve_r(col, row - 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row - 1], True)
            if not self.__cells[col][row].has_right_wall and not self.__cells[col + 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col + 1][row])
                if self.__solve_r(col + 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col + 1][row], True)
        if col == self.num_cols - 1 and row == self.num_rows - 1:  # bottom/right
            if not self.__cells[col][row].has_top_wall and not self.__cells[col][row - 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row - 1])
                if self.__solve_r(col, row - 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row - 1], True)
            if not self.__cells[col][row].has_left_wall and not self.__cells[col - 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col - 1][row])
                if self.__solve_r(col - 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col - 1][row], True)
        if col == 0 and row > 0 and row < self.num_rows - 1:  # left
            if not self.__cells[col][row].has_top_wall and not self.__cells[col][row - 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row - 1])
                if self.__solve_r(col, row - 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row - 1], True)
            if not self.__cells[col][row].has_right_wall and not self.__cells[col + 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col + 1][row])
                if self.__solve_r(col + 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col + 1][row], True)
            if not self.__cells[col][row].has_bottom_wall and not self.__cells[col][row + 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row + 1])
                if self.__solve_r(col, row + 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row + 1], True)
        if col > 0 and col < self.num_cols - 1 and row == 0:  # top
            if not self.__cells[col][row].has_left_wall and not self.__cells[col - 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col - 1][row])
                if self.__solve_r(col - 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col - 1][row], True)
            if not self.__cells[col][row].has_bottom_wall and not self.__cells[col][row + 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row + 1])
                if self.__solve_r(col, row + 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row + 1], True)
            if not self.__cells[col][row].has_right_wall and not self.__cells[col + 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col + 1][row])
                if self.__solve_r(col + 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col + 1][row], True)
        if col == self.num_cols - 1 and row > 0 and row < self.num_rows - 1:  # right
            if not self.__cells[col][row].has_top_wall and not self.__cells[col][row - 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row - 1])
                if self.__solve_r(col, row - 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row - 1], True)
            if not self.__cells[col][row].has_left_wall and not self.__cells[col - 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col - 1][row])
                if self.__solve_r(col - 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col - 1][row], True)
            if not self.__cells[col][row].has_bottom_wall and not self.__cells[col][row + 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row + 1])
                if self.__solve_r(col, row + 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row + 1], True)
        if col > 0 and col < self.num_cols - 1 and row == self.num_rows - 1:  # bottom
            if not self.__cells[col][row].has_left_wall and not self.__cells[col - 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col - 1][row])
                if self.__solve_r(col - 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col - 1][row], True)
            if not self.__cells[col][row].has_top_wall and not self.__cells[col][row - 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row - 1])
                if self.__solve_r(col, row - 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row - 1], True)
            if not self.__cells[col][row].has_right_wall and not self.__cells[col + 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col + 1][row])
                if self.__solve_r(col + 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col + 1][row], True)
        if col > 0 and col < self.num_cols - 1 and row > 0 and row < self.num_rows - 1:  # middle
            if not self.__cells[col][row].has_left_wall and not self.__cells[col - 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col - 1][row])
                if self.__solve_r(col - 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col - 1][row], True)
            if not self.__cells[col][row].has_top_wall and not self.__cells[col][row - 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row - 1])
                if self.__solve_r(col, row - 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row - 1], True)
            if not self.__cells[col][row].has_right_wall and not self.__cells[col + 1][row].visited:
                self.__cells[col][row].draw_move(self.__cells[col + 1][row])
                if self.__solve_r(col + 1, row):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col + 1][row], True)
            if not self.__cells[col][row].has_bottom_wall and not self.__cells[col][row + 1].visited:
                self.__cells[col][row].draw_move(self.__cells[col][row + 1])
                if self.__solve_r(col, row + 1):
                    return True
                else:
                    self.__cells[col][row].draw_move(self.__cells[col][row + 1], True)
            return False

    def solve(self, col=0, row=0):
        return self.__solve_r(col, row)


def main():
    win = Window(800, 600)

    maze = Maze(100, 5, 11, 10, 38, 38, win)
    maze.solve()

    win.wait_for_close()

if __name__ == "__main__":
    main()
