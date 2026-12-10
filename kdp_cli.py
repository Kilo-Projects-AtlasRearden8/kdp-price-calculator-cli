#!/usr/bin/env python3
"""KDP pricing command-line interface.

Local-first tool for indie authors: compute KDP print and ebook pricing,
royalty tiers, and break-even points. Scenarios are stored in local JSON;
no accounts, keys, or network access required.

Usage:
    python3 kdp_cli.py ebook 7.99 --size-mb 3 --option 70
    python3 kdp_cli.py print 13.99 --pages 200 --ink bw
    python3 kdp_cli.py break-even print --pages 200 --ink bw
    python3 kdp_cli.py scenario save my-book ebook 7.99 --size-mb 3 --option 70
    python3 kdp_cli.py scenario list
    python3 kdp_cli.py scenario show my-book
"""

import argparse
import json
import sys

from kdp_calc import (
    ebook_break_even,
    ebook_delivery,
    ebook_royalty,
    money,
    print_break_even,
    print_cost,
    print_royalty,
)
import kdp_storage


def cmd_ebook(args):
    royalty, delivery = ebook_royalty(
        args.price, file_size_mb=args.size_mb, royalty_option=args.option
    )
    eligible = royalty is not None
    print(json.dumps(
        {
            "kind": "ebook",
            "price": money(args.price),
            "royalty_option": args.option,
            "eligible": eligible,
            "royalty": money(royalty) if eligible else None,
            "delivery_cost": money(delivery),
            "net_after_delivery": money(args.price - delivery),
        },
        indent=2,
    ))
    return 0


def cmd_print(args):
    royalty, cost = print_royalty(args.price, args.pages, ink=args.ink)
    print(json.dumps(
        {
            "kind": "print",
            "price": money(args.price),
            "pages": args.pages,
            "ink": args.ink,
            "printing_cost": money(cost),
            "royalty_rate": 0.60,
            "royalty": money(royalty),
        },
        indent=2,
    ))
    return 0


def cmd_break_even(args):
    if args.target == "print":
        price = print_break_even(args.pages, ink=args.ink)
        cost = print_cost(args.pages, ink=args.ink)
        print(json.dumps(
            {
                "kind": "print break-even",
                "pages": args.pages,
                "ink": args.ink,
                "printing_cost": money(cost),
                "royalty_rate": 0.60,
                "break_even_price": money(price),
            },
            indent=2,
        ))
    else:
        price = ebook_break_even(file_size_mb=args.size_mb, royalty_option=args.option)
        delivery = ebook_delivery(args.size_mb)
        print(json.dumps(
            {
                "kind": "ebook break-even",
                "royalty_option": args.option,
                "file_size_mb": args.size_mb,
                "delivery_cost": money(delivery),
                "break_even_price": money(price),
            },
            indent=2,
        ))
    return 0


def cmd_scenario_save(args):
    if args.target == "ebook":
        royalty, delivery = ebook_royalty(
            args.price, file_size_mb=args.size_mb, royalty_option=args.option
        )
        inputs = {
            "price": args.price,
            "size_mb": args.size_mb,
            "royalty_option": args.option,
        }
        result = {
            "royalty": money(royalty) if royalty is not None else None,
            "delivery_cost": money(delivery),
        }
        kind = "ebook"
    else:
        royalty, cost = print_royalty(args.price, args.pages, ink=args.ink)
        inputs = {"price": args.price, "pages": args.pages, "ink": args.ink}
        result = {"royalty": money(royalty), "printing_cost": money(cost)}
        kind = "print"
    entry = kdp_storage.add_scenario(args.name, kind, inputs, result)
    print(json.dumps(entry, indent=2))
    return 0


def cmd_scenario_list(args):
    scenarios = kdp_storage.load_scenarios()
    if not scenarios:
        print("No saved scenarios.")
        return 0
    for entry in scenarios:
        print(f"{entry['name']}  ({entry['kind']})  {entry['created_at']}")
    return 0


def cmd_scenario_show(args):
    entry = kdp_storage.find_scenario(args.name)
    if entry is None:
        print(f"Scenario not found: {args.name}", file=sys.stderr)
        return 1
    print(json.dumps(entry, indent=2))
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="kdp_cli.py",
        description="KDP print and ebook pricing calculator (local-first).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ebook = sub.add_parser("ebook", help="ebook royalty estimate")
    p_ebook.add_argument("price", type=float)
    p_ebook.add_argument("--size-mb", type=float, default=0.0, help="ebook file size in MB")
    p_ebook.add_argument(
        "--option", type=int, choices=[35, 70], default=70, help="royalty option"
    )
    p_ebook.set_defaults(func=cmd_ebook)

    p_print = sub.add_parser("print", help="paperback royalty estimate")
    p_print.add_argument("price", type=float)
    p_print.add_argument("pages", type=int, help="page count")
    p_print.add_argument(
        "--ink", choices=["bw", "color"], default="bw", help="interior ink type"
    )
    p_print.set_defaults(func=cmd_print)

    p_be = sub.add_parser("break-even", help="break-even price")
    be_sub = p_be.add_subparsers(dest="target", required=True)
    p_be_print = be_sub.add_parser("print", help="paperback break-even price")
    p_be_print.add_argument("pages", type=int)
    p_be_print.add_argument("--ink", choices=["bw", "color"], default="bw")
    p_be_print.set_defaults(func=cmd_break_even)
    p_be_ebook = be_sub.add_parser("ebook", help="ebook break-even price")
    p_be_ebook.add_argument("--size-mb", type=float, default=0.0)
    p_be_ebook.add_argument("--option", type=int, choices=[35, 70], default=70)
    p_be_ebook.set_defaults(func=cmd_break_even)

    p_sc = sub.add_parser("scenario", help="saved scenarios")
    sc_sub = p_sc.add_subparsers(dest="action", required=True)
    p_sc_save = sc_sub.add_parser("save", help="save a pricing scenario")
    p_sc_save.add_argument("name")
    p_sc_save.add_argument("target", choices=["ebook", "print"])
    p_sc_save.add_argument("price", type=float)
    p_sc_save.add_argument("--pages", type=int)
    p_sc_save.add_argument("--ink", choices=["bw", "color"], default="bw")
    p_sc_save.add_argument("--size-mb", type=float, default=0.0)
    p_sc_save.add_argument("--option", type=int, choices=[35, 70], default=70)
    p_sc_save.set_defaults(func=cmd_scenario_save)
    p_sc_list = sc_sub.add_parser("list", help="list saved scenarios")
    p_sc_list.set_defaults(func=cmd_scenario_list)
    p_sc_show = sc_sub.add_parser("show", help="show a saved scenario")
    p_sc_show.add_argument("name")
    p_sc_show.set_defaults(func=cmd_scenario_show)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
