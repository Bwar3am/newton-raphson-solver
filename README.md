# Newton-Raphson Solver

A desktop application for finding roots of equations with the Newton-Raphson method, including convergence analysis, an iteration table, and plots.

Built with Python, CustomTkinter, SymPy, and Matplotlib.

## Features

- Enter any single-variable function as text, for example `x**3 - 2*x - 5` or `sin(x) - x/2`
- The derivative is computed symbolically with SymPy, so you do not need to enter it
- Configurable initial guess, tolerance, and maximum number of iterations
- Iteration table with x_n, f(x_n), f'(x_n), x_(n+1), and the error of each step
- Plot of the function with the tangent steps of every iteration
- Error-per-iteration plot on a logarithmic axis
- Estimated order of convergence (close to 2 for simple roots)
- Clear messages when the method fails: zero derivative, divergence, or too many iterations


## Screenshots

### Function plot with tangent steps
![Plot](figures/plot.png)
Solving `x**3 - 2*x - 5` with initial guess `3`.

### Iteration table
![Table](figures/table.png)

### Error per iteration
![Error](figures/error.png)
Quadratic convergence: the error drops very fast on the logarithmic axis.

### When the method fails
![Failure](figures/failure.png)
Solving `x**3 - 2*x + 2` with initial guess `0`: the iterations bounce between 0 and 1 forever.



## How it works

Starting from an initial guess x0, each step computes:

```
x_(n+1) = x_n - f(x_n) / f'(x_n)
```

The iteration stops when |x_(n+1) - x_n| is smaller than the tolerance, or when it fails (derivative near zero, values growing without bound, or the iteration limit is reached).

The order of convergence is estimated from the last three step errors:

```
p ≈ ln(e_(n+1) / e_n) / ln(e_n / e_(n-1))
```

## Installation

Python 3.9 or newer is recommended.

```bash
git clone https://github.com/Bwar3am/newton-raphson-solver.git
cd newton-raphson-solver
pip install -r requirements.txt
```

## Usage

```bash
python newton_app.py
```

1. Type the function in the **Function f(x)** field
2. Set the initial guess, tolerance, and maximum iterations
3. Click **Solve**
4. Explore the **Plot**, **Table**, and **Error** tabs

### Input tips

- Use `**` or `^` for powers: `x**3` or `x^3`
- Use SymPy function names: `sin(x)`, `cos(x)`, `exp(x)`, `log(x)`, `sqrt(x)`
- Always write multiplication explicitly: `2*x`, not `2x`

### Examples

| Function | Initial guess | Root |
|---|---|---|
| `x**3 - 2*x - 5` | `2` | ≈ 2.0945515 |
| `cos(x) - x` | `1` | ≈ 0.7390851 |
| `exp(x) - 3` | `1` | ≈ 1.0986123 |

Try `x**3 - 2*x - 5` with initial guess `0` to see what happens when the derivative becomes a problem.

## Project structure

```
newton-raphson-solver/
├── newton_app.py
├── requirements.txt
├── README.md
└── .gitignore
```

The numerical logic (`parse_function`, `newton_raphson`, `order_of_convergence`) is kept separate from the GUI class, so it can be tested or reused on its own.

## Roadmap

- [ ] Multivariable Newton method for systems of equations (Jacobian matrix)
- [ ] Comparison with other methods (bisection, secant)
- [ ] Export of the iteration table to CSV
- [ ] Windows executable with PyInstaller

## Author

Barsam ([@Bwar3am](https://github.com/Bwar3am))

## License

MIT License. See the `LICENSE` file for details.