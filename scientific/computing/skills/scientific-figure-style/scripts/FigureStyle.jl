module FigureStyle

using CairoMakie
using CairoMakie.Makie
using CairoMakie.Makie: MathTeXEngine
using Colors
using GeometryBasics
using LaTeXStrings
using Printf

const MTE = MathTeXEngine
const FTA = MTE.FreeTypeAbstraction

export SUGAWA_PALETTE, DEFAULT_PALETTE, OKABE_ITO_SUBSET, FULL_OKABE_ITO, TOL_MUTED,
       LINESTYLES, MARKERS,
       PRINT_COL_PT, PRINT_TEXT_PT, CAPTION_PT, VENUE_PRINT_WIDTHS,
       font_pt_for, discover_font_dir, register_times_fonts, register_stix_fonts,
       configure_times_math!, figure_theme, set_figure_style!,
       cell_edges, pale_fill, linear_y_ticks, fmt_ticks,
       hatch_pattern, finalize_figure,
       SYSTEM_TIMES_FONT_DIR, SYSTEM_STIX_FONT_DIR

# ── Palettes ──────────────────────────────────────────────────────────────────

const SUGAWA_PALETTE = [
    "#D62728",  # crimson
    "#3A66B0",  # steel blue
    "#2E8B57",  # forest green
    "#D99B26",  # amber
    "#000000",  # black
]
const DEFAULT_PALETTE = SUGAWA_PALETTE

const OKABE_ITO_SUBSET = [
    "#0072B2",  # blue
    "#D55E00",  # vermillion
    "#009E73",  # bluish green
    "#CC79A7",  # reddish purple
    "#000000",  # black
]

const FULL_OKABE_ITO = [
    "#E69F00", "#56B4E9", "#009E73", "#F0E442",
    "#0072B2", "#D55E00", "#CC79A7", "#000000",
]

const TOL_MUTED = [
    "#CC6677", "#332288", "#DDCC77", "#117733", "#88CCEE",
    "#882255", "#44AA99", "#999933", "#AA4499",
]

const LINESTYLES = [:solid, :dash, :dashdot, :dot]
const MARKERS    = [:circle, :rect, :utriangle, :diamond, :dtriangle, :xcross, :cross]

# ── Print widths & typography constants ───────────────────────────────────────

const PRINT_COL_PT  = 245.0
const PRINT_TEXT_PT = 508.0
const CAPTION_PT    = 9.0

const VENUE_PRINT_WIDTHS = Dict(
    "pra"       => (col_mm=86.0, full_mm=179.0, col_pt=PRINT_COL_PT, full_pt=PRINT_TEXT_PT),
    "aps"       => (col_mm=86.0, full_mm=179.0, col_pt=PRINT_COL_PT, full_pt=PRINT_TEXT_PT),
    "commsphys" => (col_mm=88.0, mid_mm=120.0, full_mm=180.0, col_pt=249.45, mid_pt=340.16, full_pt=510.24),
    "nature"    => (col_mm=88.0, mid_mm=120.0, full_mm=180.0, col_pt=249.45, mid_pt=340.16, full_pt=510.24),
)

"""
    font_pt_for(drawn_width_pt, printed_width_pt; target_pt=CAPTION_PT)

Drawn font size (in pt) that prints at `target_pt` when scaled to `printed_width_pt`.
"""
font_pt_for(drawn_width_pt::Real, printed_width_pt::Real; target_pt::Real=CAPTION_PT) =
    Float64(target_pt) * Float64(drawn_width_pt) / Float64(printed_width_pt)

font_pt_for(fig::Figure, printed_width_pt::Real; target_pt::Real=CAPTION_PT) =
    font_pt_for(Float64(fig.scene.viewport[].widths[1]), printed_width_pt; target_pt=target_pt)

# ── Local Times New Roman + STIXGeneral font registration ─────────────────────

const SYSTEM_TIMES_FONT_DIR = "/opt/workstation-config/scientific/computing/assets/fonts/times-new-roman"
const SYSTEM_STIX_FONT_DIR  = "/opt/workstation-config/scientific/computing/assets/fonts/stix"

const _LOWERCASE_GREEK = (
    'α', 'β', 'γ', 'δ', 'ε', 'ϵ', 'ζ', 'η', 'θ', 'ϑ', 'ι', 'κ', 'ϰ', 'λ',
    'μ', 'ν', 'ξ', 'ο', 'π', 'ϖ', 'ρ', 'ϱ', 'ς', 'σ', 'τ', 'υ', 'φ', 'ϕ',
    'χ', 'ψ', 'ω', '∂',
)

"""
    discover_font_dir(subdir; start_dir=@__DIR__, fallback=nothing)

Walk upward from `start_dir` for `assets/fonts/<subdir>` (and `computing/assets/fonts/<subdir>`),
falling back to `fallback` when no project-local copy exists.
"""
function discover_font_dir(
    subdir::AbstractString;
    start_dir::AbstractString=@__DIR__,
    fallback::Union{Nothing, AbstractString}=nothing,
)
    dir = abspath(start_dir)
    for _ in 1:8
        for rel in (joinpath("assets", "fonts", subdir),
                    joinpath("computing", "assets", "fonts", subdir))
            cand = joinpath(dir, rel)
            isdir(cand) && return cand
        end
        parent = dirname(dir)
        parent == dir && break
        dir = parent
    end
    if fallback !== nothing && isdir(fallback)
        return abspath(fallback)
    end
    error("Could not locate font directory for '$subdir' above '$start_dir' or fallback '$fallback'.")
end

"""
    register_times_fonts(font_dir=nothing)

Verify and return the four local Times New Roman face paths as a NamedTuple.
Prefers project-local `assets/fonts/times-new-roman/`, falling back to the
workstation shared bundle under `/opt/workstation-config/scientific/`.
"""
function register_times_fonts(font_dir::Union{Nothing, AbstractString}=nothing)
    dir = font_dir === nothing ?
          discover_font_dir("times-new-roman"; fallback=SYSTEM_TIMES_FONT_DIR) :
          abspath(font_dir)
    paths = (
        regular    = joinpath(dir, "times.ttf"),
        bold       = joinpath(dir, "timesbd.ttf"),
        italic     = joinpath(dir, "timesi.ttf"),
        bolditalic = joinpath(dir, "timesbi.ttf"),
    )
    for (face, p) in pairs(paths)
        isfile(p) || error("Missing Times New Roman font file ($face): $p")
        f = FTA.FTFont(p)
        f.family_name == "Times New Roman" ||
            error("Expected 'Times New Roman' for $p, got '$(f.family_name)'")
    end
    return paths
end

"""
    register_stix_fonts(stix_dir=nothing)

Verify and return the STIXGeneral (+ STIXNonUnicode-Italic) math font paths.
Prefers project-local `assets/fonts/stix/`, falling back to the workstation shared bundle.
"""
function register_stix_fonts(stix_dir::Union{Nothing, AbstractString}=nothing)
    dir = stix_dir === nothing ?
          discover_font_dir("stix"; fallback=SYSTEM_STIX_FONT_DIR) :
          abspath(stix_dir)
    paths = (
        regular    = joinpath(dir, "STIXGeneral.ttf"),
        italic     = joinpath(dir, "STIXGeneralItalic.ttf"),
        bold       = joinpath(dir, "STIXGeneralBol.ttf"),
        bolditalic = joinpath(dir, "STIXGeneralBolIta.ttf"),
        nonuni_ita = joinpath(dir, "STIXNonUniIta.ttf"),
    )
    for (face, p) in pairs(paths)
        isfile(p) || error("Missing STIX font file ($face): $p")
    end
    return paths
end

"""
    configure_times_math!(; stix_font_dir=nothing)

Configure `MathTeXEngine` to render math using `STIXGeneral` + `STIXNonUnicode-Italic`
(`\\mathcal{A..Z}` via PUA `0xE22D..0xE246`) with zero `NewCMMath` delimiter leaks.
"""
function configure_times_math!(; stix_font_dir::Union{Nothing, AbstractString}=nothing)
    stix = register_stix_fonts(stix_font_dir)
    reg_ft = FTA.FTFont(stix.regular)
    ita_ft = FTA.FTFont(stix.italic)
    non_ft = FTA.FTFont(stix.nonuni_ita)

    special = Dict{Char, Tuple{String, Int}}()
    for ch in _LOWERCASE_GREEK
        idx = MTE.glyph_index(ita_ft, ch)
        if idx > 0
            special[ch] = (stix.italic, Int(idx))
        else
            idx2 = MTE.glyph_index(reg_ft, ch)
            idx2 > 0 && (special[ch] = (stix.regular, Int(idx2)))
        end
    end
    for op in ('∑', '∫', '−', '̃', '̂')
        idx = MTE.glyph_index(reg_ft, op)
        idx > 0 && (special[op] = (stix.regular, Int(idx)))
    end
    for (k, _) in enumerate('A':'Z')
        bold_sc = Char(0x1D4D0 + k - 1)
        pua_cal = Char(0xE22D + k - 1)
        idx = MTE.glyph_index(non_ft, pua_cal)
        idx > 0 && (special[bold_sc] = (stix.nonuni_ita, Int(idx)))
    end
    hbar_idx = MTE.glyph_index(ita_ft, 'ħ')
    hbar_idx > 0 && (special['ħ'] = (stix.italic, Int(hbar_idx)))

    fonts_dict = Dict{Symbol, String}(
        :regular    => stix.regular,
        :italic     => stix.italic,
        :bold       => stix.bold,
        :bolditalic => stix.bolditalic,
        :math       => stix.regular,
    )

    # Override MathTeXEngine's default delimiter math font so `(`, `)`, `[`, `]` never leak to NewCMMath.
    MTE._default_fonts[:math] = stix.regular

    ff = MTE.FontFamily(
        fonts_dict;
        font_mapping = copy(MTE._default_font_mapping),
        font_modifiers = deepcopy(MTE._default_font_modifiers),
        special_chars = special,
        slant_angle = 13.0,
        thickness = 0.045,
    )
    MTE.set_texfont_family!(ff)
    return ff
end

# ── Theme ─────────────────────────────────────────────────────────────────────

"""
    figure_theme(; palette=DEFAULT_PALETTE, fontsize=CAPTION_PT, tick_direction=:out,
                   font_dir=nothing, spinewidth=1.0, linewidth=1.8, ticksize=4.0)

Return a Makie `Theme` implementing the Times New Roman + STIX + Sugawa scientific style.
"""
function figure_theme(;
    palette::AbstractVector{<:AbstractString}=DEFAULT_PALETTE,
    fontsize::Real=CAPTION_PT,
    tick_direction::Symbol=:out,
    font_dir::Union{Nothing, AbstractString}=nothing,
    spinewidth::Real=1.0,
    linewidth::Real=1.8,
    ticksize::Real=4.0,
)
    faces = register_times_fonts(font_dir)
    colors = parse.(Colorant, palette)
    talign = tick_direction === :in ? 1 : (tick_direction === :out ? 0 : 0.5)
    fs = Float64(fontsize)
    sw = Float64(spinewidth)
    lw = Float64(linewidth)
    ts = Float64(ticksize)

    Theme(
        fontsize = fs,
        figure_padding = (8, 8, 6, 6),
        fonts = (;
            regular     = faces.regular,
            bold        = faces.bold,
            italic      = faces.italic,
            bold_italic = faces.bolditalic,
        ),
        backgroundcolor = :white,
        palette = (; color = colors, marker = MARKERS, linestyle = LINESTYLES),
        Axis = (;
            backgroundcolor = :white,
            spinewidth = sw,
            topspinevisible = true,
            rightspinevisible = true,
            bottomspinevisible = true,
            leftspinevisible = true,
            topspinecolor = :black,
            rightspinecolor = :black,
            bottomspinecolor = :black,
            leftspinecolor = :black,
            xgridvisible = false,
            ygridvisible = false,
            xminorgridvisible = false,
            yminorgridvisible = false,
            xtickalign = talign,
            ytickalign = talign,
            xticksize = ts,
            yticksize = ts,
            xtickwidth = sw,
            ytickwidth = sw,
            xtickcolor = :black,
            ytickcolor = :black,
            xticklabelsize = fs,
            yticklabelsize = fs,
            xlabelsize = fs,
            ylabelsize = fs,
            titlesize = fs,
            titlefont = :regular,
            xlabelfont = :regular,
            ylabelfont = :regular,
            xticklabelfont = :regular,
            yticklabelfont = :regular,
            xticklabelpad = 3.0,
            yticklabelpad = 3.0,
            xlabelpadding = 4.0,
            ylabelpadding = 4.0,
            titlegap = 4.0,
        ),
        Colorbar = (;
            spinewidth = sw,
            tickalign = 0,
            ticksize = ts,
            tickwidth = sw,
            tickcolor = :black,
            ticklabelsize = fs,
            labelsize = fs,
            ticklabelfont = :regular,
            labelfont = :regular,
            ticklabelpad = 3.0,
        ),
        Legend = (;
            framevisible = false,
            backgroundcolor = (:white, 0.0),
            labelsize = fs,
            titlesize = fs,
            labelfont = :regular,
            titlefont = :regular,
            padding = (0f0, 0f0, 0f0, 0f0),
            margin = (0f0, 0f0, 0f0, 0f0),
        ),
        Lines = (;
            linewidth = lw,
        ),
        Scatter = (;
            markersize = 6.0,
            strokewidth = 0.0,
        ),
        Errorbars = (;
            linewidth = 1.0,
            whiskerwidth = 4.5,
        ),
    )
end

"""
    set_figure_style!(; palette=DEFAULT_PALETTE, fontsize=CAPTION_PT, tick_direction=:out,
                        font_dir=nothing, stix_font_dir=nothing, kwargs...)

Activate both the Times New Roman Makie theme and the STIXGeneral MathTeXEngine family.
"""
function set_figure_style!(;
    palette::AbstractVector{<:AbstractString}=DEFAULT_PALETTE,
    fontsize::Real=CAPTION_PT,
    tick_direction::Symbol=:out,
    font_dir::Union{Nothing, AbstractString}=nothing,
    stix_font_dir::Union{Nothing, AbstractString}=nothing,
    kwargs...,
)
    configure_times_math!(; stix_font_dir=stix_font_dir)
    th = figure_theme(; palette=palette, fontsize=fontsize,
                        tick_direction=tick_direction, font_dir=font_dir, kwargs...)
    set_theme!(th)
    return th
end

# ── Geometry, color & tick helpers ────────────────────────────────────────────

"""
    cell_edges(centers; lo=nothing, hi=nothing) -> Vector{Float64}

Bin edges for a cell-edge heatmap (`heatmap!(ax, edges_x, edges_y, Z)`).
"""
function cell_edges(centers::AbstractVector{<:Real}; lo=nothing, hi=nothing)
    c = Float64.(centers)
    length(c) >= 2 || throw(ArgumentError("centers must have at least two points"))
    edges = Vector{Float64}(undef, length(c) + 1)
    @inbounds for i in 1:(length(c) - 1)
        edges[i + 1] = 0.5 * (c[i] + c[i + 1])
    end
    edges[1]   = lo === nothing ? c[1] - 0.5 * (c[2] - c[1]) : Float64(lo)
    edges[end] = hi === nothing ? c[end] + 0.5 * (c[end] - c[end - 1]) : Float64(hi)
    return edges
end

"""
    pale_fill(hexcolor, amount=0.72) -> RGB{Float64}

Blend `hexcolor` toward white by `amount` (`0` = full color, `1` = white).
"""
function pale_fill(hexcolor, amount::Real=0.72)
    c = convert(RGB{Float64}, hexcolor isa AbstractString ? parse(Colorant, hexcolor) : hexcolor)
    a = Float64(amount)
    return RGB{Float64}(
        c.r + (1.0 - c.r) * a,
        c.g + (1.0 - c.g) * a,
        c.b + (1.0 - c.b) * a,
    )
end

"""
    fmt_ticks(vals, decimals) -> Vector{String}

Format numeric ticks with uniform decimal places and ASCII minus sign.
"""
function fmt_ticks(vals::AbstractVector{<:Real}, decimals::Int)
    return map(vals) do v
        vclean = abs(v) < 1e-12 ? 0.0 : Float64(v)
        if decimals <= 0
            string(round(Int, vclean))
        else
            Printf.format(Printf.Format("%.$(decimals)f"), vclean)
        end
    end
end

"""
    linear_y_ticks(low, high; steps=(0.05, 0.1, 0.2, 0.25, 0.3, 0.5, 1.0, 2.0, 5.0, 10.0, 20.0, 25.0))

Choose 4–5 clean decimal tick positions inside `[low, high]` and return `(positions, labels, decimals)`.
"""
function linear_y_ticks(low::Real, high::Real; max_ticks::Int=5)
    span = Float64(high) - Float64(low)
    span > 0 || return ([Float64(low)], fmt_ticks([Float64(low)], 1), 1)
    raw_step = span / max(1, max_ticks - 1)
    mag = 10.0 ^ floor(log10(raw_step))
    best = Float64[]
    for mult in (1.0, 1.5, 2.0, 2.5, 3.0, 5.0, 10.0)
        step = mult * mag
        k0 = ceil(Int, (low - 1e-12 * max(1.0, abs(low))) / step)
        k1 = floor(Int, (high + 1e-12 * max(1.0, abs(high))) / step)
        cand = [round(k * step; digits=10) for k in k0:k1]
        cand = filter(v -> low - 1e-12 <= v <= high + 1e-12, cand)
        if length(best) < length(cand) <= max_ticks
            best = cand
        end
        length(best) >= max(3, max_ticks - 1) && break
    end
    isempty(best) && (best = collect(range(Float64(low), Float64(high); length=max_ticks)))
    decimals = 0
    for v in best
        for p in 0:6
            if abs(v - round(v; digits=p)) < 1e-10
                decimals = max(decimals, p)
                break
            end
        end
    end
    return (best, fmt_ticks(best, decimals), decimals)
end

"""
    hatch_pattern(linecolor; background_color=:white, tilesize=(14, 14), width=1.6, direction=Vec2f(1, 1))

Create a diagonal hatching `LinePattern` for Makie bars and legend swatches.
"""
function hatch_pattern(
    linecolor;
    background_color = :white,
    tilesize::Tuple{Int, Int} = (14, 14),
    width::Real = 1.6,
    direction::Vec2f = Vec2f(1, 1),
)
    Makie.LinePattern(
        direction = direction,
        width = Float32(width),
        tilesize = tilesize,
        linecolor = linecolor,
        backgroundcolor = background_color,
    )
end

"""
    finalize_figure(fig, basepath; dpi=300)

Save `fig` to both vector PDF (`basepath.pdf`, `pt_per_unit=1.0`) and 300-DPI raster PNG
(`basepath.png`, `px_per_unit=dpi/72`) assuming `fig` `size` is specified in points.
"""
function finalize_figure(fig::Figure, basepath::AbstractString; dpi::Real=300)
    base = endswith(basepath, ".pdf") || endswith(basepath, ".png") ?
           first(splitext(basepath)) : String(basepath)
    pdf_path = base * ".pdf"
    png_path = base * ".png"
    mkpath(dirname(abspath(pdf_path)))
    CairoMakie.save(pdf_path, fig; pt_per_unit = 1.0)
    CairoMakie.save(png_path, fig; px_per_unit = Float64(dpi) / 72.0)
    return (pdf = pdf_path, png = png_path)
end

end # module FigureStyle
