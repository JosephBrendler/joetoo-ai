#!/usr/bin/env python3
# Copyright 2026 Joseph Brendler
# SPDX-License-Identifier: GPL-3.0-or-later
"""general-purpose reusable Python utilities for Joetoo projects

initially developed and distributed privately within joetoo-kwin;
this module is intended to graduate into an independently maintained
Joetoo Python library when additional consumers justify that transition

keep public import names stable, prefer standard-library dependencies,
centralize reusable mechanisms rather than application-specific policy,
and avoid import-time initialization or dependencies on consumers
"""


def is_exact_int(value: object) -> bool:
    """determine whether an object is an ordinary Python integer

    Args:
        value: any Python object to be examined

    Returns:
        bool: True only when the actual type of value is int;
            False for every other type, including subclasses of int

    Examples:
        42                  -> True
        True                -> False
        False               -> False
        42.0                -> False
        '42'                -> False
        None                -> False
        IntEnum member      -> False
        custom int subclass -> False

    use at validation boundaries where the data contract requires an
    actual integer rather than an object that behaves like one;
    range checks, interpretation and error handling belong to the caller
    """
    # isinstance(value, int) accepts ordinary integers AND instances
    # of classes derived from int;
    # Python bool is an int subclass, so isinstance(True, int) and
    # isinstance(False, int) both return True, although neither value
    # is an ordinary integer suitable for a strict numerical field
    #
    # explicitly excluding bool would still permit IntEnum members and
    # custom int subclasses; such subclasses may override comparisons
    # and numerical operations, so excluding only bool is insufficient
    # for an exact built-in integer contract
    #
    # type(value) returns the actual type of the supplied object;
    # 'is int' compares type identity, not numerical equality, and
    # succeeds only for the built-in int type itself; even an object
    # exposing a customized __class__ attribute cannot pass this test
    #
    # pylint generally recommends isinstance() to support polymorphism;
    # deliberately waive that recommendation at this single shared
    # predicate because the callers require exact type validation
    # pylint: disable-next=unidiomatic-typecheck
    return type(value) is int
