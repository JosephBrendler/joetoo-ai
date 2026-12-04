#!/usr/bin/env python3
# Copyright 2025-2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
# the executable's hyphenated filename is a stable joetoo-kwin CLI path;
# retain that name rather than renaming it for Python's snake_case rule
# pylint: disable=invalid-name
"""predict whether planned windows remain sufficiently visible to activate

the user needs enough of each window to remain exposed to recognize it,
click it, bring it forward, and use it; a fully obscured window, or one
with too little visible area to click conveniently, is undesirable

this helper checks for an unobstructed n-by-n logical pixel region;
calculate_plan() warns when proposed stacking and geometry do not
provide that much exposure

called as a short-lived offline helper by calculate_plan() in the
Bash launch planner with a positive minimum square size and
whitespace-separated plan rows;

if exposed() returns false, main() warns the user that the planned
window may be obscured (not visible or clickable) because other windows
are stacked above it and it is not sufficiently exposed beyond their extents

stdin row: DESKTOP LAYER SLOT X Y WIDTH HEIGHT
argv[1]: min_window_exposure_px, a positive integer in logical pixels
stdout: zero or more diagnostic lines for planned windows lacking an
    unobscured square of that size; empty output means no predicted warnings
exit: zero for a completed prediction, including reported exposure warnings;
    malformed arguments or rows can raise an exception and exit nonzero

all coordinates describe proposed KWin frame rectangles, not client content,
decorations, actual compositor stacking, or verified pointer hit targets
this helper neither interacts with KWin nor launches any applications

Notes:
(1) intended stacking order is under, panel, over;
within a layer, later recipe entries are stacked higher;
only higher entries on the same desktop can occlude this window;
actual occlusion also depends on rectangle overlap

(2) the default 'graphical' and 'terminal' regions have been chosen to
leave exposed margins around 'under' windows;
configurable geometry can alter those margins, so we must still check;
exposure requires an unobstructed n-by-n square, not merely visible pixels
"""
import sys


# the algorithm keeps separate coordinates for target and occluders;
# the named locals make the geometry easier to follow
# pylint: disable-next=too-many-locals
def exposed(rect, above, n):
    """test whether rect contains an n-by-n square not covered by above,
    which main() constructs as higher and passes as the second
    argument to exposed(); inside exposed() it is named above;
    check whether a planned window has a sufficiently large unobstructed area,
    to be clickable (this is a prediction, not a test)
    (i.e. test whether the planned window will be exposed by at least
     the specified n-pixel amount - normally 32x32 pixels, empirically
     chosen, to predict a clickable amount of exposure)

    rect: (x, y, width, height) of the window being assessed
    above: list populated in main(); rectangles of geometry
        (x, y, width, height) stacked above this planned window
    n: positive square side length in logical pixels
    return: bool; True if at least one n x n square fits without positive-area
        intersection with any rectangle above, False otherwise
    prerequisites: caller supplies integer coordinates, positive frame sizes
        and positive n; this function does not validate these values
    side effects: none; touching an occluder edge is permitted
    """
    x, y, w, h = rect
    # an n-by-n square cannot fit inside a narrower or shorter frame
    if w < n or h < n:
        return False

    # a feasible square can slide horizontally until it meets the
    # target edge or an occluder edge;
    # test those boundaries, not every pixel;
    # 'above' is a list of rectangles; each rectangle is itself a list
    # containing four integer values in the order (x, y, width, height);
    # the for statement unpacks those values into a, b, c, d;
    # only the X coordinate and width are needed to construct xs

    # do not confuse the (x, y, width, height) geometry description
    # with the Python tuple data structure;
    # rect is a list; e.g. rect_list = [100, 50, 400, 300]
    # rect is not a tuple; a tuple example would be:
    # rect_tuple = (100, 50, 400, 300)
    # a tuple is an ordered collection of values that cannot be
    # modified after creation; this property is called immutability
    # main() currently constructs rectangles as lists using
    # list(map(int, other[3:])); higher is therefore a list of lists;
    # exposed() only reads their values, so tuples would also work;
    # list mutability is not required by this exposure algorithm
    # higher is a list of lists; main() passes it as the second
    # argument to exposed() with exposed(list(map(int, row[3:])),
    # higher, n)
    # this supplies a list for rect and a list of lists for above

    # Note: this program also uses actual tuples --
    # e.g. xs.update((a - n, a + c)) creates a two-element tuple
    # with two calculated values
    # another example compares two tuples:
    # (rank[other[1]], j) > (rank[layer], i)
    # note: in Python, commas generally create tuples, not the
    # parentheses themselves
    # a = (10, 20)  # tuple
    # b = 10, 20    # also a tuple
    # c = (10)      # integer, not tuple
    # d = (10,)     # one-element tuple

    # x, y, w, h = rect   <------ unpacks rect's geometry
    # rect = [ x, y, w, h ]  <--- assign rect as a list
    # other_var = x, y, w, h  <-- tuple with the same values;
    # commas, not parentheses, make it a tuple

    # only x/width matter;
    # a-n puts the square's right edge at an occluder's left edge;
    # a+c puts its left edge at that occluder's right edge
    xs = {x, x + w - n}
    # xs is a Python set, which automatically discards duplicate positions;
    # its first two values are the target's left edge and the rightmost
    # position where an n-wide square fits inside the target window

    # iterate over all rectangles in the 'above' collection,
    # mapping a, b, c, d to each rectangle's x, y, w, h respectively
    # this is sequence unpacking of each rectangle's coordinates
    for a, b, c, d in above:
        # these two candidate x positions place the proposed square immediately
        # to the left or right of the occluding rectangle;
        # i.e. exposed horizontally - check in outer loop below
        # other x positions may also work if the square fits vertically
        # above or below the occluding rectangle - check in inner loop below
        xs.update((a - n, a + c))

    # examine each candidate x position in xs;
    # some positions were derived from occluders outside the target frame,
    # so we must skip positions where the square cannot fit horizontally;
    # 'a' now represents the proposed squares left edge, rather than
    # the x coordinate unpacked in the preceding loop
    for a in xs:
        # check whether an exposure square fits horizontally at this x;
        # if it does, search vertically for a clear position;
        # ignore origins outside the target's valid horizontal range;
        # set iteration order is irrelevant because only existence matters
        # (this if is indented because it controls this outer for loop)
        if not x <= a <= x + w - n:
            continue   # a is out of bounds

        # for each valid candidate x, examine every rectangle in above again;
        # the generator expression contains an inner for loop, which runs
        # once for every rectangle in above;
        # unpack c, b, e, d as occluder X, Y, width, height respectively;
        #
        # its if condition selects only rectangles that overlap the proposed
        # square horizontally; horizontal overlap alone does not mean the
        # square is obscured; a clear vertical position may still exist;
        #
        # each selected rectangle produces a vertical interval (b-n, b+d)
        # representing square-top Y positions that would cause an overlap;
        # sorted() collects these intervals in ascending order for the
        # vertical search that follows
        intervals = sorted(
            (b - n, b + d)   # calculate blocked Y positions
            # new loop mapping c=x, b=y, e=w, d=h for each occluder
            for c, b, e, d in above   # examine every obstructing rectangle
            # this if is a generator-expression filter, not a loop
            # control statement; it selects contributing rectangles
            # this expression checks whether the proposed square and
            # the newly selected  above rectangle overlap horizontally
            if a < c + e and a + n > c   # only if it overlaps horizontally
            # for each matching rectangle, the generator yields
            # the forbidden Y-position interval (b - n, b + d);
            # sorted() consumes these pairs and builds intervals
        )

        # start at the window's top; advance beyond intervals that
        # contain candidate, including overlapping or nested intervals
        candidate = y
        # unpack each interval's lower and upper bounds
        for low, high in intervals:
            # intervals are sorted by their lower y bounds;
            # if the next interval begins at or after candidate y, the proposed
            # square is clear here, and no subsequent interval
            # can obstruct it; equality means the square only touches an edge
            if low >= candidate:
                # candidate is clear; no need to inspect more intervals
                break

            # advance to the interval's upper edge only if it is later;
            # max() preserves candidate when the interval ended earlier
            candidate = max(candidate, high)

        # return True as soon as any qualifying exposed square is found
        # candidate is an unobstructed square-top y position;
        # the square must also fit entirely inside the target frame,
        # so its top cannot exceed the target's bottom edge minus n;
        # the horizontal fit was already established by the outer loop
        if candidate <= y + h - n:
            # an n-by-n square fits inside the target and is not
            # obscured by any of the rectangles above it
            return True

    # no qualifying exposed square was found - so return False
    return False


def main():
    """read planner rows and print exposure warnings without changing state

    called by joetoo-kwin via joetoo-kwin-plan-functions calculate_plan(),
    which sends the planned rows, in desktop layer slot x y w h format,
    to this helper's stdin, and min_window_exposure_px as argv[1],
    in original recipe order;
    no options or independent file discovery;
    only checks for exposure of all planned windows, including panel-layer;
    exposed() returns True when sufficient exposure is predicted;
    main() then prints nothing for that window;
    otherwise, warnings are informational, not process failures;
    invalid standalone input is not normalized or caught here;
    Python's argument, indexing, conversion and lookup errors
    remain nonzero failures

    """
    # the Bash caller validates min_window_exposure_px before invoking us;
    # and it passes that value to this helper as argv[1];
    # int() converts its decimal text to a pixel count
    n = int(sys.argv[1])

    # buffer rows so the original row index can break same-layer ties;
    # split() discards whitespace and skips blank lines, without eval
    rows = [line.split() for line in sys.stdin if line.strip()]

    # iterate over rows, assigning enumeration index to i and row text to row
    for i, row in enumerate(rows):
        # unpack the first three row elements as desktop, layer, slot
        # other[3:] below supplies x, y, width and height
        desktop, layer, slot = row[:3]

        # increasing rank is bottom-to-top stacking intent;
        # within the same layer, later recipe rows stack above earlier ones
        rank = {'under': 0, 'panel': 1, 'over': 2}

        # only windows on this desktop can obscure the current frame;
        # tuple comparison checks layer rank first, original row index second;
        # other[3:] supplies X Y WIDTH HEIGHT after planner validation

        # assemble planned windows with higher intended stacking order
        # these may obscure the current planned window
        # this list is passed as the second argument to exposed(), where
        # the parameter named 'above' refers to this same list;

        # exposed() receives this list as its above argument
        higher = [
            # convert the four rectangle fields into integers
            list(map(int, other[3:]))
            # examine every planned window, retaining its original recipe index
            for j, other in enumerate(rows)
            # include windows on this desktop with higher stacking order
            if other[0] == desktop
            # other[0] is desktop; other[1] is the jth row's layer
            and (rank[other[1]], j) > (rank[layer], i)
        ]

        # warn when no n-by-n square remains unobscured by higher;
        # the planner treats this as advisory, not a launch failure
        if not exposed(list(map(int, row[3:])), higher, n):
            print(
                f'desktop [{desktop}] slot [{slot}]: overlap; desired '
                f'{n}x{n} logical-pixel exposure cannot be maintained'
            )


if __name__ == '__main__':
    main()
