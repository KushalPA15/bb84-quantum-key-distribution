"""
BB84 QKD Security Simulator - interactive dashboard.

    streamlit run dashboard/app.py

All results come from the same simulation code used by src/main.py
(Qiskit Aer simulator, not real quantum hardware). This file only handles
layout and user input; the physics lives in src/ and the charts in charts.py.
"""

import sys
from pathlib import Path

import altair as alt
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
from qiskit.exceptions import QiskitError
from qiskit_aer.aererror import AerError
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import charts  # noqa: E402
from attacks import SCENARIOS, max_undetected_fraction  # noqa: E402
from bb84_protocol import xor_with_key  # noqa: E402
from experiments import (  # noqa: E402
    experiment_7_attack_scenarios, experiment_8_key_length, noise_sweep,
)
from pipeline import QKDParameters, run_qkd_session  # noqa: E402
from privacy_amplification import toeplitz_matrix  # noqa: E402
from quantum_circuit import build_bb84_circuit  # noqa: E402

STATES = {(0, 0): "|0⟩", (1, 0): "|1⟩", (0, 1): "|+⟩", (1, 1): "|−⟩"}
CHART = {"width": "stretch"}

st.set_page_config(page_title="BB84 QKD Security Simulator", page_icon="🔐",
                   layout="wide")


# ---------------------------------------------------------------- caching
@st.cache_data(show_spinner="Simulating qubits on Qiskit Aer…")
def simulate(n, eve, noise, sample_fraction, threshold, passes, epsilon,
             seed):
    return run_qkd_session(QKDParameters(
        n_qubits=n, eve_fraction=eve, noise_level=noise,
        sample_fraction=sample_fraction, qber_threshold=threshold,
        cascade_passes=passes, epsilon=epsilon, seed=seed))


@st.cache_data(show_spinner="Running interception sweep…")
def sweep_interception(seed, n, noise, fractions):
    return experiment_7_attack_scenarios(seed, fractions, n, noise)


@st.cache_data(show_spinner="Running noise sweep…")
def sweep_noise(seed, n, eve, levels):
    return noise_sweep(seed, levels, n, eve)


@st.cache_data(show_spinner="Running key-length sweep…")
def sweep_lengths(seed, sizes, noise, eve):
    return experiment_8_key_length(seed, sizes, noise, eve)


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Simulation parameters")
    with st.form("params"):
        n_qubits = st.slider("Qubits sent by Alice", 100, 4000, 1000, 100)
        scenario = st.radio(
            "Eavesdropping scenario",
            ["none", "partial", "full", "custom"],
            format_func=lambda k: SCENARIOS[k].label if k in SCENARIOS
            else "Custom interception probability", index=0)
        custom = st.slider("Interception probability (custom)", 0.0, 1.0,
                           0.3, 0.05)
        noise = st.slider("Channel noise (depolarising strength)", 0.0, 0.3,
                          0.0, 0.01)
        with st.expander("Protocol settings"):
            sample_fraction = st.slider("Share of sifted key revealed for "
                                        "QBER estimation", 0.05, 0.5, 0.2,
                                        0.05)
            threshold = st.slider("QBER abort threshold", 0.05, 0.25, 0.11,
                                  0.01)
            passes = st.slider("Cascade passes", 1, 10, 6)
            eps_exp = st.select_slider("Privacy-amplification ε = 10^-k",
                                       options=list(range(4, 17, 2)), value=10)
            seed = st.number_input("Random seed", 0, 10**6, 2026, 1)
        st.form_submit_button("Run simulation", type="primary",
                              width="stretch")

eve_fraction = SCENARIOS[scenario].eve_fraction if scenario in SCENARIOS \
    else custom

st.title("🔐 BB84 Quantum Key Distribution Security Simulator")
st.caption("Alice and Bob build a shared secret key from single qubits "
           "simulated with **Qiskit Aer**. Eve may run an intercept-and-"
           "resend attack. This is a software simulation, not real quantum "
           "hardware, and the keys are not suitable for real security.")

try:
    result = simulate(n_qubits, float(eve_fraction), float(noise),
                      float(sample_fraction), float(threshold), int(passes),
                      10.0 ** -eps_exp, int(seed))
except (ValueError, TypeError) as err:
    st.error(f"Invalid parameters: {err}")
    st.stop()
except (QiskitError, AerError) as err:
    st.error(f"Qiskit Aer could not complete the simulation: {err}")
    st.stop()

t = result.transmission
rec, amp = result.reconciliation, result.amplification
params = result.params

# ---------------------------------------------------------------- headline
if result.accepted:
    st.success(f"✅ {result.status}")
elif result.detected:
    st.error(f"🚨 {result.status}")
else:
    st.warning(f"⚠️ {result.status}")

m = st.columns(6)
m[0].metric("Qubits sent", params.n_qubits)
m[1].metric("Sifted key", result.sifted_length,
            f"{result.sifted_length / params.n_qubits:.0%} kept",
            delta_color="off")
m[2].metric("Sample QBER", f"{result.sample_qber:.1%}",
            f"limit {params.qber_threshold:.0%}",
            delta_color="inverse" if result.detected else "off")
m[3].metric("Errors in sifted key", result.sifted_errors,
            help="Simulation ground truth - Alice and Bob only see the sample.")
m[4].metric("Bits revealed by Cascade", rec.bits_revealed if rec else "—")
m[5].metric("Final secure key", f"{result.final_key_length} bits")

# ---------------------------------------------------------------- diagram
intercepted = int((t.eve_bits >= 0).sum())
eve_node = (f'eve [label="Eve\\nintercepts {intercepted} qubits", '
            'shape=box, style="rounded,filled", fillcolor="#ffe1cc"];'
            if intercepted else
            'eve [label="(no eavesdropper)", shape=box, style="rounded,dashed",'
            ' fontcolor="#8c959f", color="#8c959f"];')
dot = f"""
digraph {{
  rankdir=LR; bgcolor="transparent";
  node [fontname="Helvetica", fontsize=12];
  edge [fontname="Helvetica", fontsize=10];
  alice [label="Alice\\n{params.n_qubits} random bits + bases",
         shape=box, style="rounded,filled", fillcolor="#dbe9fb"];
  bob [label="Bob\\nmeasures in random bases",
       shape=box, style="rounded,filled", fillcolor="#dbe9fb"];
  {eve_node}
  alice -> eve [label="quantum channel\\n(qubits)", color="#257de0",
                penwidth=2];
  eve -> bob [label="noise {params.noise_level:.0%}", color="#257de0",
              penwidth=2];
  bob -> alice [label="classical channel (public):\\nbases, QBER sample, "
                "{rec.bits_revealed if rec else 0} parity bits, hash seed",
                style=dashed, color="#666666", constraint=false];
}}"""
st.graphviz_chart(dot, width="stretch")

tabs = st.tabs(["1 · Quantum transmission", "2 · Basis sifting",
                "3 · Eve & QBER", "4 · Error correction",
                "5 · Privacy amplification", "6 · Final key",
                "7 · Experiments"])

# ---------------------------------------------------------------- tab 1
with tabs[0]:
    st.subheader("Each qubit is one Qiskit circuit")
    st.markdown(
        "Alice encodes a random bit in a random basis (**Z**: |0⟩/|1⟩, "
        "**X**: |+⟩/|−⟩). If Eve intercepts, she measures in her own random "
        "basis and resends what she saw. Bob measures in a random basis.")
    show = st.slider("Qubits to list", 10, min(200, params.n_qubits), 20)
    rows = []
    for i in range(show):
        eb = int(t.eve_bits[i])
        rows.append({
            "#": i, "Alice bit": int(t.alice_bits[i]),
            "Alice basis": "ZX"[t.alice_bases[i]],
            "State sent": STATES[(int(t.alice_bits[i]), int(t.alice_bases[i]))],
            "Eve result": "—" if eb < 0 else eb,
            "Bob basis": "ZX"[t.bob_bases[i]],
            "Bob bit": int(t.bob_bits[i]),
            "Bases match": bool(t.matching[i]),
            "Error": bool(t.matching[i] and t.alice_bits[i] != t.bob_bits[i]),
        })
    df = pd.DataFrame(rows)

    def _style(row):
        if row["Error"]:
            return ["background-color: #ffd8d3"] * len(row)
        if not row["Bases match"]:
            return ["color: #8c959f"] * len(row)
        return [""] * len(row)

    st.dataframe(df.style.apply(_style, axis=1), hide_index=True,
                 width="stretch")
    st.caption("Grey rows are discarded in sifting; red rows are sifted "
               "bits where Bob got the wrong value.")

    c1, c2 = st.columns([1, 2])
    with c1:
        q = st.number_input("Show the circuit of qubit #", 0,
                            params.n_qubits - 1, 0)
        eb = int(t.eve_bits[q])
        st.write(f"Alice: bit {t.alice_bits[q]} in "
                 f"{'ZX'[t.alice_bases[q]]}, Bob basis "
                 f"{'ZX'[t.bob_bases[q]]}, Eve: "
                 f"{'not listening' if eb < 0 else 'intercepted'}")
    with c2:
        # Eve's basis is not stored, so draw her circuit with her basis
        # set to Bob's basis only when she intercepted (illustrative).
        circuit = build_bb84_circuit(
            int(t.alice_bits[q]), int(t.alice_bases[q]), int(t.bob_bases[q]),
            None if eb < 0 else int(t.bob_bases[q]))
        st.pyplot(circuit.draw("mpl", style="iqp"), width="content")
    if eb >= 0:
        st.caption("Eve's basis choice is not stored per qubit, so the "
                   "drawing shows the structure of her measure-and-resend "
                   "step rather than her exact basis.")

# ---------------------------------------------------------------- tab 2
with tabs[1]:
    st.subheader("Bob announces his bases; they keep only the matches")
    matches = int(t.matching.sum())
    c = st.columns(3)
    c[0].metric("Bases compared", params.n_qubits)
    c[1].metric("Bases matched", matches,
                f"{matches / params.n_qubits:.1%} (theory 50%)",
                delta_color="off")
    c[2].metric("Discarded", params.n_qubits - matches)
    k = min(64, params.n_qubits)
    st.altair_chart(charts.bit_strip([
        ("Alice basis", t.alice_bases[:k], "basis"),
        ("Bob basis", t.bob_bases[:k], "basis"),
        ("Bases match?", ~t.matching[:k], "flag"),
        ("Alice bit", t.alice_bits[:k], "bit"),
        ("Bob bit", t.bob_bits[:k], "bit"),
    ], f"First {k} positions (red = bases differ, position dropped)"), **CHART)
    st.markdown("**Sifted keys (first 96 bits)**")
    st.code("Alice: " + "".join(map(str, t.alice_key[:96])) + "\n"
            "Bob:   " + "".join(map(str, t.bob_key[:96])), language=None)

# ---------------------------------------------------------------- tab 3
with tabs[2]:
    st.subheader("Eve's interception and the QBER test")
    st.altair_chart(charts.qber_gauge(result.sample_qber, result.true_qber,
                                      result.theory_qber,
                                      params.qber_threshold), **CHART)
    c = st.columns(4)
    seen = t.eve_key >= 0
    c[0].metric("Qubits Eve intercepted", intercepted,
                f"{intercepted / params.n_qubits:.0%}", delta_color="off")
    c[1].metric("Sifted bits Eve measured", int(seen.sum()))
    c[2].metric("…of which she got right",
                f"{np.mean(t.eve_key[seen] == t.alice_key[seen]):.1%}"
                if seen.any() else "—", "theory 75%", delta_color="off")
    errs = t.alice_key != t.bob_key
    c[3].metric("Errors on intercepted / clean bits",
                f"{int(errs[seen].sum())} / {int(errs[~seen].sum())}")
    st.markdown(
        f"Alice and Bob publicly compare **{len(result.sample_indices)}** "
        f"random sifted bits and find a QBER of **{result.sample_qber:.2%}** "
        f"(theory for these settings: {result.theory_qber:.2%}). "
        f"{'This is **above** the limit, so they abort.' if result.detected else 'This is within the limit, so they continue.'}")
    st.info(f"With {params.noise_level:.0%} noise, Eve can intercept up to "
            f"about **{max_undetected_fraction(params.qber_threshold, params.noise_level):.0%}"
            "** of the qubits before the *expected* QBER reaches the "
            "threshold. Errors from noise and from Eve look the same, so "
            "every error is treated as if Eve caused it.")
    k = min(64, result.sifted_length)
    st.altair_chart(charts.bit_strip([
        ("Alice", t.alice_key[:k], "bit"),
        ("Eve", t.eve_key[:k], "eve"),
        ("Bob", t.bob_key[:k], "bit"),
        ("Error?", errs[:k], "flag"),
    ], f"First {k} sifted bits ('-' = Eve did not intercept)"), **CHART)

# ---------------------------------------------------------------- tab 4
with tabs[3]:
    st.subheader("Error correction: simplified Cascade")
    if rec is None:
        st.warning("Skipped - the protocol aborted at the QBER test.")
    else:
        c = st.columns(5)
        c[0].metric("Errors before", rec.errors_before,
                    help="Simulation ground truth")
        c[1].metric("Errors after", rec.errors_after)
        c[2].metric("Bits revealed publicly", rec.bits_revealed,
                    f"{rec.bits_revealed / len(rec.alice_key):.0%} of key",
                    delta_color="off")
        c[3].metric("Initial block size", rec.initial_block_size)
        c[4].metric("Verification hash", "match ✅" if rec.verified
                    else "differ ❌")
        st.markdown(
            f"{rec.passes} passes · {rec.parity_checks} block parities · "
            f"{rec.binary_search_steps} binary-search parities · "
            f"{rec.verification_bits}-bit verification hash.")
        st.altair_chart(charts.key_comparison(
            rec.alice_key, rec.bob_key_before, rec.bob_key_after), **CHART)
        st.warning(
            "**Reconciliation is not free.** Every parity is sent over the "
            "public classical channel, so Eve learns up to "
            f"**{rec.bits_revealed} bits** of information about the key. "
            "Privacy amplification must remove this.")
        with st.expander("How Cascade works"):
            st.markdown(
                "1. Split the key into blocks of about 0.73 / QBER bits.\n"
                "2. Alice announces each block's parity; a mismatch means an "
                "odd number of errors.\n"
                "3. Binary search (more parities) finds one wrong bit; Bob "
                "flips it.\n"
                "4. Next pass: shuffle positions publicly, double the block "
                "size, repeat.\n"
                "5. Fixing a bit changes the parity of its blocks in earlier "
                "passes, so those are searched again (the *cascade*).\n"
                "6. Finally both compare a short hash to confirm the keys "
                "match.")

# ---------------------------------------------------------------- tab 5
with tabs[4]:
    st.subheader("Privacy amplification: Toeplitz hashing")
    if amp is None:
        st.warning("Skipped - the protocol aborted before this stage.")
    else:
        c = st.columns(4)
        c[0].metric("Input key", f"{amp.input_length} bits")
        c[1].metric("Final key", f"{amp.output_length} bits",
                    f"{amp.compression_ratio:.0%} kept", delta_color="off")
        c[2].metric("QBER used", f"{result.pa_qber:.2%}",
                    help="95% Wilson upper bound derived from the public "
                         "QBER sample. This is conservative but is not a "
                         "finite-key security proof.")
        c[3].metric("Hash seed (public)", amp.hash_seed)
        left, right = st.columns(2)
        with left:
            st.altair_chart(charts.reduction_waterfall([
                ("Reconciled key", amp.input_length),
                ("Eve's possible info n·h(Q)", amp.eve_info_bound_bits),
                ("Cascade parities revealed", amp.leaked_bits),
                ("Safety margin 2·log₂(1/ε)", amp.safety_margin_bits),
            ]), **CHART)
        with right:
            st.markdown("**Eve's knowledge, measured in the simulation**")
            st.altair_chart(charts.agreement_bars(
                amp.eve_agreement_before, amp.eve_agreement_after), **CHART)
            st.caption("Eve's best guess: her measurement where she "
                       "intercepted, a coin toss elsewhere. 50% means she "
                       "knows nothing.")
        st.markdown(
            "Final length = n·(1 − h(QBER)) − revealed bits − 2·log₂(1/ε). "
            "Each output bit is the XOR of many input bits, so a single "
            "unknown input bit makes Eve's output bit a coin toss.")
        if amp.output_length:
            r, ccols = min(16, amp.output_length), min(48, amp.input_length)
            st.altair_chart(charts.toeplitz_heatmap(
                toeplitz_matrix(amp.input_length, amp.output_length,
                                amp.hash_seed)[:r, :ccols]), **CHART)
            st.caption(f"Top-left {r}×{ccols} corner of the "
                       f"{amp.output_length}×{amp.input_length} matrix - "
                       "constant along each diagonal.")
    st.caption("This uses the asymptotic Shor-Preskill style key-length "
               "formula. It ignores finite-size effects and is an "
               "educational estimate, not a proof of unconditional security.")

# ---------------------------------------------------------------- tab 6
with tabs[5]:
    st.subheader("Final key")
    st.altair_chart(charts.stage_bars(result.stage_lengths), **CHART)
    if result.accepted:
        key = result.final_alice_key
        c = st.columns(4)
        c[0].metric("Final key length", f"{len(key)} bits")
        c[1].metric("Key rate", f"{len(key) / params.n_qubits:.1%}",
                    "of qubits sent", delta_color="off")
        c[2].metric("Share of ones", f"{key.mean():.1%}")
        c[3].metric("Alice = Bob", "yes ✅" if np.array_equal(
            key, result.final_bob_key) else "no ❌")
        st.code(charts.bits_to_hex(key), language=None)
        st.markdown("**Try it: one-time-pad encryption with this key**")
        msg = st.text_input("Message", "Meet at 5 pm", max_chars=200)
        try:
            enc = xor_with_key(msg.encode(), key)
            dec = xor_with_key(enc, result.final_bob_key).decode()
            st.write(f"Encrypted (hex): `{enc.hex()}` → Bob decrypts: "
                     f"**{dec}**")
        except ValueError as err:
            st.warning(f"{err} Send more qubits or use a shorter message.")
    else:
        st.error("No final key: " + result.status)

# ---------------------------------------------------------------- tab 7
with tabs[6]:
    st.subheader("Experiments")
    st.caption("Each point is a fresh simulation with its own seed. Error "
               "bars are 95% confidence intervals; dashed lines are theory.")
    exp_n = st.select_slider("Qubits per run", [500, 1000, 2000], 1000)

    st.markdown("#### QBER versus interception probability")
    if st.button("Run interception sweep"):
        st.session_state["sweep_int"] = sweep_interception(
            int(seed), exp_n, float(noise),
            (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0))
    if "sweep_int" in st.session_state:
        d = pd.DataFrame(st.session_state["sweep_int"])
        d["decision"] = np.where(d["accepted"], "Accepted", "Rejected")
        st.altair_chart(charts.measured_vs_theory(
            d[["eve_fraction", "true_qber", "theory_qber", "margin_95",
               "decision"]].rename(columns={"true_qber": "qber"}),
            "eve_fraction", "qber", "theory_qber", "Interception probability",
            "QBER", threshold=params.qber_threshold), **CHART)
        st.dataframe(d[["eve_fraction", "sifted_bits", "sifted_errors",
                        "true_qber", "theory_qber", "sample_qber",
                        "attack_detected", "final_key_bits",
                        "eve_agreement_before_pa", "eve_agreement_after_pa",
                        "decision"]], hide_index=True, width="stretch")

    st.markdown("#### QBER versus channel noise")
    if st.button("Run noise sweep"):
        levels = (0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30)
        st.session_state["sweep_noise"] = (
            sweep_noise(int(seed), exp_n, 0.0, levels)
            + sweep_noise(int(seed) + 50, exp_n, float(max(eve_fraction, 0.0))
                          or 1.0, levels))
    if "sweep_noise" in st.session_state:
        d = pd.DataFrame(st.session_state["sweep_noise"])
        d["series"] = d["eve_fraction"].map(lambda f: f"Eve on {f:.0%}")
        st.altair_chart(charts.measured_vs_theory(
            d, "noise_level", "qber", "theory", "Channel noise level", "QBER",
            series="series", threshold=params.qber_threshold), **CHART)

    st.markdown("#### Final key length versus transmission size")
    if st.button("Run key-length sweep"):
        st.session_state["sweep_len"] = sweep_lengths(
            int(seed), (250, 500, 1000, 2000, 4000), float(noise),
            float(eve_fraction))
    if "sweep_len" in st.session_state:
        d = pd.DataFrame(st.session_state["sweep_len"])
        long = d.melt("qubits_sent", ["sifted_bits", "bits_after_sample",
                                      "final_key_bits"], "stage", "bits")
        st.altair_chart(alt.Chart(long).mark_line(point=True).encode(
            x=alt.X("qubits_sent:Q", title="Qubits sent"),
            y=alt.Y("bits:Q", title="Key length (bits)"),
            color=alt.Color("stage:N", title=None,
                            legend=alt.Legend(orient="bottom")),
            tooltip=["qubits_sent", "stage", "bits"],
        ).properties(height=320, width="container"), **CHART)
        last = d.iloc[-1]
        st.markdown(f"**Key reduction after privacy amplification "
                    f"({int(last['qubits_sent'])} qubits)**")
        if last["eve_info_bound_bits"] is None or \
                pd.isna(last["eve_info_bound_bits"]):
            st.warning(last["status"])
        else:
            st.altair_chart(charts.reduction_waterfall([
                ("Qubits sent", last["qubits_sent"]),
                ("Sifting (bases differ)",
                 last["qubits_sent"] - last["sifted_bits"]),
                ("Public QBER sample", last["sample_bits"]),
                ("Eve's possible info n·h(Q)", last["eve_info_bound_bits"]),
                ("Cascade parities revealed", last["ec_bits_revealed"]),
                ("Safety margin", last["safety_margin_bits"]),
            ]), **CHART)
        st.dataframe(d, hide_index=True, width="stretch")
