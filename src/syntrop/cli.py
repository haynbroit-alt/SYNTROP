"""Command-line interface for SYNTROP verification, GloTEC, economics, and live oracle."""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict
from typing import Sequence

from syntrop.economics import PROFILES, stress_test
from syntrop.glotec import compare_prediction, fetch_latest_glotec
from syntrop.live import DEFAULT_STATUS_URL, fetch_live_status
from syntrop import oracle as _oracle


def _cmd_status(args: argparse.Namespace) -> int:
    _, summary = fetch_live_status(url=args.url)
    if args.json:
        print(json.dumps(asdict(summary), indent=2, ensure_ascii=False))
        return 0

    print(f"SYNTROP Live Status ({summary.system}) — generated {summary.generated}")
    print(f"Dataset   : {summary.data_rows} rows ({summary.data_from} -> {summary.data_to}) [{summary.data_source}]")
    print(f"Ledger    : {summary.ledger_last_hash} (valid SHA-256 hex: {summary.ledger_hash_valid})")
    print(
        f"Next Pred : {summary.next_prediction.tec_tecu_predicted} ± {summary.next_prediction.sigma_tecu} TECU "
        f"for {summary.next_prediction.target_time_utc} (from {summary.next_prediction.issued_from_observation})"
    )
    print("\nUnseen Test Benchmark (v1, n=32):")
    for m in summary.test_unseen:
        print(f"  - {m.name:14s}: MAE={m.mae_tecu:.4f} TECU | RMSE={m.rmse_tecu:.4f} | Bias={m.bias_tecu:+.4f}")
    if summary.evolution_horizons:
        print(f"\nWalk-Forward Evolution ({summary.evolution_data_rows} rows):")
        for h in summary.evolution_horizons:
            print(
                f"  - {h.horizon:4s}: CV-selected={h.selected_by_cv:20s} | "
                f"Test MAE(sel)={h.test_mae_selected:.4f} | Ridge+={h.test_mae_ridge_enrichi:.4f} | "
                f"JEPA-res={h.test_mae_jepa_residuel:.4f} | q90={h.coverage_q90:.4f}"
            )
    print(f"\nHonesty   : {summary.honesty}")
    return 0


def _cmd_glotec(args: argparse.Namespace) -> int:
    lat_bounds = (args.lat_min, args.lat_max) if args.lat_min is not None and args.lat_max is not None else None
    lon_bounds = (args.lon_min, args.lon_max) if args.lon_min is not None and args.lon_max is not None else None
    stats = fetch_latest_glotec(lat_bounds=lat_bounds, lon_bounds=lon_bounds)
    comp = None
    if args.predicted is not None:
        comp = compare_prediction(stats.mean_tecu, args.predicted, args.sigma)

    if args.json:
        out = {"stats": asdict(stats)}
        if comp is not None:
            out["comparison"] = asdict(comp)
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    print(f"NOAA SWPC GloTEC 2D URT — {stats.time_tag}")
    print(f"Source : {stats.source_url}")
    print(f"Points : {stats.valid_points} valid / {stats.total_features} total")
    print(
        f"TEC    : min={stats.min_tecu:.2f} | mean={stats.mean_tecu:.2f} | "
        f"median={stats.median_tecu:.2f} | p95={stats.p95_tecu:.2f} | max={stats.max_tecu:.2f} TECU"
    )
    if comp is not None:
        print(
            f"Check  : observed={comp.observed_tecu:.3f} vs predicted={comp.predicted_tecu:.3f} "
            f"± {comp.sigma_tecu:.3f} TECU (err={comp.error_tecu:+.3f}, z={comp.z_score:.2f}, "
            f"within_1sigma={comp.within_1sigma})"
        )
    return 0


def _cmd_economics(args: argparse.Namespace) -> int:
    res = stress_test(
        args.profile,
        b2b_utilization=args.b2b_utilization,
        afrr_discount=args.afrr_discount,
        token_shock=args.token_shock,
        electricity_price=args.electricity_price,
    )
    if args.json:
        print(json.dumps(asdict(res), indent=2, ensure_ascii=False))
        return 0

    payback_str = f"{res.payback_years:.2f} yr" if res.payback_years is not None else "never"
    print(f"SYNTROP Unit Economics — {res.profile_name}")
    print(f"Assumptions : B2B util={res.b2b_utilization:.0%}, aFRR haircut={res.afrr_discount:.0%}, token shock={res.token_shock:.0%}, elec={res.electricity_price} {res.currency}/kWh")
    print(f"Gross Rev   : {res.gross_revenue:.2f} {res.currency}/yr ({res.revenue_per_kwh:.2f} {res.currency}/kWh)")
    print(f"OpEx        : {res.total_opex:.2f} {res.currency}/yr (energy: {res.energy_cost:.2f})")
    print(f"EBITDA      : {res.ebitda:.2f} {res.currency}/yr | EBIT: {res.ebit:.2f} {res.currency}/yr")
    print(f"Payback     : {payback_str} | Self-financing ratio: {res.self_financing_ratio:.2f}x")
    print(f"Note        : {res.caveat}")
    return 0


def _cmd_oracle_cycle(args: argparse.Namespace) -> int:
    res = _oracle.run_cycle(
        args.ledger,
        args.status,
        tsa_dir=args.tsa_dir,
        tsa_index_path=args.tsa_index,
        enable_tsa=not args.no_tsa,
    )
    st = res["status"]
    print(json.dumps({
        "appended": len(res["appended"]),
        "tsa_anchored_new": len(res["tsa_proofs"]),
        "tsa_status": res["tsa_status"],
        "latest_prediction": st["latest_prediction"],
        "latest_tsa_proof": st["latest_tsa_proof"],
        "rolling_metrics": st["rolling_metrics"],
    }, indent=2, ensure_ascii=False))
    return 0 if st["rolling_metrics"]["chain_valid"] else 1


def _cmd_oracle_verify(args: argparse.Namespace) -> int:
    ok, count, head, errors = _oracle.verify_chain(args.ledger)
    tsa_ok, tsa_count, tsa_errors = True, 0, []
    if not args.no_tsa and args.tsa_index and os.path.exists(args.tsa_index):
        tsa_ok, tsa_count, tsa_errors = _oracle.verify_tsa_index(args.ledger, args.tsa_index, args.tsa_dir)
    print(json.dumps({
        "chain_valid": ok,
        "entries": count,
        "head_hash": head,
        "errors": errors,
        "tsa_valid": tsa_ok,
        "tsa_verified_count": tsa_count,
        "tsa_errors": tsa_errors,
    }, indent=2))
    return 0 if (ok and tsa_ok) else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="syntrop", description="SYNTROP verification, GloTEC, and economics CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Fetch and verify live status from syntrop.lasto.workers.dev")
    p_status.add_argument("--url", default=DEFAULT_STATUS_URL, help="Status JSON endpoint URL")
    p_status.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    p_status.set_defaults(func=_cmd_status)

    p_glotec = sub.add_parser("glotec", help="Fetch latest NOAA SWPC GloTEC 2D URT grid and compute stats")
    p_glotec.add_argument("--lat-min", type=float, default=None)
    p_glotec.add_argument("--lat-max", type=float, default=None)
    p_glotec.add_argument("--lon-min", type=float, default=None)
    p_glotec.add_argument("--lon-max", type=float, default=None)
    p_glotec.add_argument("--predicted", type=float, default=None, help="Optional predicted TECU to compare")
    p_glotec.add_argument("--sigma", type=float, default=2.54, help="Uncertainty sigma in TECU")
    p_glotec.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    p_glotec.set_defaults(func=_cmd_glotec)

    p_econ = sub.add_parser("economics", help="Run transparent unit-economics & stress test (modeled projections)")
    p_econ.add_argument("--profile", choices=sorted(PROFILES.keys()), default="syntrop-1")
    p_econ.add_argument("--b2b-utilization", type=float, default=1.0)
    p_econ.add_argument("--afrr-discount", type=float, default=0.0)
    p_econ.add_argument("--token-shock", type=float, default=0.0)
    p_econ.add_argument("--electricity-price", type=float, default=None)
    p_econ.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    p_econ.set_defaults(func=_cmd_economics)

    p_oc = sub.add_parser("oracle-cycle", help="Run one live oracle cycle (score due predictions, emit +3h forecast)")
    p_oc.add_argument("--ledger", default="data/live_ledger.jsonl")
    p_oc.add_argument("--status", default="data/live_status.json")
    p_oc.add_argument("--tsa-dir", default="data/tsa")
    p_oc.add_argument("--tsa-index", default="data/live_tsa_index.jsonl")
    p_oc.add_argument("--no-tsa", action="store_true", help="Disable RFC 3161 external TSA timestamping")
    p_oc.set_defaults(func=_cmd_oracle_cycle)

    p_ov = sub.add_parser("oracle-verify", help="Verify the SHA-256 hash chain and RFC 3161 TSA proofs of the live ledger")
    p_ov.add_argument("--ledger", default="data/live_ledger.jsonl")
    p_ov.add_argument("--tsa-dir", default="data/tsa")
    p_ov.add_argument("--tsa-index", default="data/live_tsa_index.jsonl")
    p_ov.add_argument("--no-tsa", action="store_true", help="Skip RFC 3161 TSA proof verification")
    p_ov.set_defaults(func=_cmd_oracle_verify)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


def main_status(argv: Sequence[str] | None = None) -> int:
    return main(["status", *(argv if argv is not None else sys.argv[1:])])


def main_glotec(argv: Sequence[str] | None = None) -> int:
    return main(["glotec", *(argv if argv is not None else sys.argv[1:])])


def main_economics(argv: Sequence[str] | None = None) -> int:
    return main(["economics", *(argv if argv is not None else sys.argv[1:])])
