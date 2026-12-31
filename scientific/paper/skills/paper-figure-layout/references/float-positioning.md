# Float Positioning Guide

## Understanding LaTeX Float Algorithm

LaTeX uses an algorithm to place floats (figures and tables) with the goal of:
1. Keeping floats near their reference in the text
2. Preventing floats from disrupting page layout
3. Filling pages efficiently

## Position Specifiers Explained

### `[h]` - Here
Places the float exactly where it appears in the source code.
- **Warning**: If the float doesn't fit, LaTeX may ignore this and use other positions
- Avoid using alone: `[h]` alone often causes floats to drift

### `[t]` - Top
Places the float at the top of the current or next page.

### `[b]` - Bottom
Places the float at the bottom of the current or next page.

### `[p]` - Page of Floats
Creates a separate page containing only floats.

### `[!]` - Override
Overrides some of LaTeX's float placement restrictions.

## Combination Order Matters

| Parameter | Meaning | Priority |
|-----------|---------|----------|
| `[h]` | Here (exact location) | Highest |
| `[t]` | Top of page | Medium |
| `[b]` | Bottom of page | Medium |
| `[p]` | Separate float page | Lowest |
| `[!]` | Override LaTeX defaults | - |

```latex
\begin{figure}[htbp]  % Order of preference
```

LaTeX will try positions in this order:
1. `h` - Here
2. `t` - Top
3. `b` - Bottom
4. `p` - Float page

Strong recommendation for important floats:

```latex
\begin{figure}[!htbp]  % Force LaTeX to respect your order
\end{figure}
```

Avoid single `[h]` which can cause floats to drift.

## Common Problems

### Float at End of Document

**Problem**: Figures appear after all text, near references.

**Cause**: Using `[h]` when the float cannot fit.

**Solution**:
```latex
% Change from:
\begin{figure}[h]

% To:
\begin{figure}[htbp]
% Or:
\begin{figure}[!htbp]
```

### Float Takes Entire Page

**Problem**: A single figure occupies a whole page.

**Cause**: `[p]` creates a float page when no other position works, or the figure is large.

**Solution**:
```latex
% Remove p from specifier
\begin{figure}[htb]
```

Alternative when a large float still pushes text away (keep sizing edits outside normal positioning-only passes unless requested):
```latex
% Add stretch / reduce visual footprint to encourage text to flow around
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.7\textwidth]{figure.pdf}
  \caption{Caption}
  % Add space to encourage text to flow around
\end{figure}
```

### Float Placement Too Late

**Problem**: Figure 2 appears after Section 3.

**Cause**: LaTeX's float algorithm.

**Solutions**:
1. Move float closer to its reference in source
2. Use `[!htbp]` to force earlier placement
3. Use `\FloatBarrier` from `placeins`:
```latex
\usepackage{placeins}
\section{My Section}
Text reference to \figurename~\ref{fig:myfig}.

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{fig.pdf}
  \caption{My figure}
  \label{fig:myfig}
\end{figure}
\FloatBarrier  % Prevents floats from crossing this barrier
```

## Package: placeins

The `placeins` package provides `\FloatBarrier` to prevent floats from crossing a point:

```latex
\usepackage{placeins}

\section{Section Title}
Some text.

\FloatBarrier  % No floats will cross this line

\begin{figure}[htbp]
  % Figure will stay above this barrier
\end{figure}
```

## Package: flafter

The `flafter` package ensures floats never appear before their definition:

```latex
\usepackage{flafter}

\section{Section}
As shown in \figureref{fig:future}, ...

\begin{figure}[htbp]
  % This figure will always appear after this point
  % even if placed "above" in source order
\endfigure}
```

## Float Parameters (Advanced)

You can adjust float behavior with `\makeatletter`:

```latex
\makeatletter
% Increase the fraction of page allowed for floats
renewcommand{\fraction}{0.7}

% Change total number of floats per page
renewcommand{\topnumber}{3}
renewcommand{\bottomnumber}{2}
\makeatother
```

## Cross-Column Documents

In twocolumn mode, use `figure*` and `table*`:

### Cross-Column Figure

```latex
\begin{figure*}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{wide-figure.pdf}
  \caption{Wide figure spanning both columns}
  \label{fig:wide}
\end{figure*}
```

### Cross-Column Table

```latex
\begin{table*}[htbp]
  \centering
  \begin{tabular}{lcccc}
    \toprule
    Method & A & B & C & D \\
    \midrule
    Baseline & 85.2 & 86.1 & 87.3 & 88.0 \\
    Ours & \textbf{92.1} & \textbf{91.5} & \textbf{93.2} & \textbf{94.1} \\
    \bottomrule
  \end{tabular}
  \caption{Wide table spanning both columns}
  \label{tab:wide}
\end{table*}
```

Note: `[p]` in `figure*` creates a float page in the first column only.

## Required Packages

```latex
\usepackage{subcaption}  % For subfigure/subtable
\usepackage{booktabs}    % For professional tables (not positioning)
\usepackage{placeins}    % For \FloatBarrier
```

## Best Practices

1. **Use `[htbp]` by default** - gives LaTeX flexibility while respecting order
2. **Use `[!htbp]` for important figures** - overrides some float constraints
3. **Place floats near their reference** - in source order, not necessarily final position
4. **Use `booktabs` for tables** - professional look, though this skill does not handle table formatting
5. **Use `subcaption` package** - modern replacement for `subfig`
6. **Consider `\FloatBarrier`** - for strict float control in sensitive locations

## Example Tasks

| Request | Approach |
|---------|----------|
| "Figure 1 always goes to next page" | Change `[h]` to `[htbp]` or `[!htbp]` |
| "Arrange 4 figures in 2x2 grid" | Use `subfigure` with line break `\\` |
| "Put figure and table side by side" | Use `minipage` or `subcaptionbox` |
| "Figure 2 is far from Section 2.2" | Use `[!htbp]` or add `\FloatBarrier` |
| "Wide table spans both columns" | Use `table*` instead of `table` |

## Summary Recommendations

| Situation | Recommended Specifier |
|-----------|----------------------|
| General use | `[htbp]` |
| Important figure | `[!htbp]` |
| Large figure at top | `[tb]` |
| Small figure here | `[ht]` |
| Many small figures | `[p]` |
