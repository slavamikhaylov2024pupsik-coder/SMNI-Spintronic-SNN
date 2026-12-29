import numpy as np
import matplotlib.pyplot as plt

N_IN, N_OUT = 32, 4
STEPS = 30
N_SEEDS = 15
TN_MN3SNN = 420.0

def run_trial(seed):
    rng = np.random.default_rng(seed)
    patterns = (rng.random((N_OUT, N_IN)) < 0.35).astype(float)

    def make_data(n):
        X, y = [], []
        for _ in range(n):
            lbl = rng.integers(0, N_OUT)
            rates = patterns[lbl] * 0.75 + 0.08
            X.append((rng.random((STEPS, N_IN)) < rates).astype(float))
            y.append(lbl)
        return np.array(X), np.array(y)

    X_tr, y_tr = make_data(250)
    X_te, y_te = make_data(250)

    W = rng.uniform(0.1, 0.3, (N_IN, N_OUT))
    for _ in range(45):
        for i in range(len(X_tr)):
            r_in = X_tr[i].mean(axis=0)
            pot = r_in @ W
            probs = np.exp(pot * 5.0 - np.max(pot * 5.0)); probs /= probs.sum()
            t = np.zeros(N_OUT); t[y_tr[i]] = 1.0
            W += 0.06 * np.outer(r_in, t - probs)

    G_base = 10.0 + 90.0 * (W - W.min()) / (W.max() - W.min() + 1e-6)

    def apply_physics(G, temp_K, is_afm=False):
        xtalk = 0.012 if is_afm else 0.28
        G_x = G.copy()
        for c in range(N_OUT):
            if c > 0: G_x[:, c] += xtalk * G[:, c - 1]
            if c < N_OUT - 1: G_x[:, c] += xtalk * G[:, c + 1]

        dT = max(0.0, temp_K - 300.0)
        if is_afm:
            neel_penalty = 1.0 + 3.5 * max(0.0, (temp_K - (TN_MN3SNN - 15.0)) / 30.0) ** 2
            noise_std = 0.035 * (dT / 50.0) * neel_penalty * np.mean(G)
        else:
            noise_std = 0.16 * ((dT / 50.0) ** 1.15) * np.mean(G)
        return np.clip(G_x + rng.normal(0, noise_std, G.shape), 2.0, 180.0)

    def infer_lif(X, G_phys, temp_K, metabolic=False):
        N, T, _ = X.shape
        V = np.zeros((N, N_OUT))
        spikes_out = np.zeros((N, N_OUT))
        dT = max(0.0, temp_K - 300.0)
        I_leak_mean = 2.8 * ((dT / 100.0) ** 1.6)
        v_th = (18.0 + 5.8 * I_leak_mean) if metabolic else 18.0
        energy_fJ = 0.0

        for t in range(T):
            I_thermal = rng.normal(I_leak_mean, 0.45 * I_leak_mean + 0.05, size=(N, N_OUT))
            I_syn = (X[:, t, :] @ G_phys) * 0.025 + I_thermal
            V = 0.85 * V + I_syn
            fired = (V >= v_th).astype(float)
            # Joule synaptic dissipation + spike switching energy
            energy_fJ += np.sum((X[:, t, :] @ G_phys) * 0.18) + np.sum(np.abs(I_thermal)) * 12.0 + np.sum(fired) * 45.0
            spikes_out += fired
            V[fired > 0] = 0.0
        return np.mean(np.argmax(spikes_out, axis=1) == y_te) * 100.0, (energy_fJ / N) / 1000.0

    temps = np.linspace(300, 460, 9)
    res = {"fm": [], "afm_raw": [], "smni": [], "e_raw": [], "e_smni": []}
    for T_k in temps:
        G_fm = apply_physics(G_base, T_k, is_afm=False)
        G_afm = apply_physics(G_base, T_k, is_afm=True)
        a_fm, _ = infer_lif(X_te, G_fm, T_k, metabolic=False)
        a_raw, e_raw = infer_lif(X_te, G_afm, T_k, metabolic=False)
        a_smni, e_smni = infer_lif(X_te, G_afm, T_k, metabolic=True)
        res["fm"].append(a_fm); res["afm_raw"].append(a_raw); res["smni"].append(a_smni)
        res["e_raw"].append(e_raw); res["e_smni"].append(e_smni)
    return temps, res

print("Running final thermal-leakage Monte-Carlo benchmark (15 seeds)...")
all_fm, all_raw, all_smni, all_er, all_es = [], [], [], [], []
for s in range(N_SEEDS):
    temps, r = run_trial(100 + s)
    all_fm.append(r["fm"]); all_raw.append(r["afm_raw"]); all_smni.append(r["smni"])
    all_er.append(r["e_raw"]); all_es.append(r["e_smni"])

m_fm, s_fm = np.mean(all_fm, axis=0), np.std(all_fm, axis=0)
m_raw, s_raw = np.mean(all_raw, axis=0), np.std(all_raw, axis=0)
m_smni, s_smni = np.mean(all_smni, axis=0), np.std(all_smni, axis=0)
m_er, m_es = np.mean(all_er, axis=0), np.mean(all_es, axis=0)

print("\nTemp (K / C) | FM-MRAM-SNN | Raw AFM-SNN | SMNI (AFM+Meta) | Raw AFM Energy | SMNI Energy")
print("-" * 92)
for i, T_k in enumerate(temps):
    print(f" {int(T_k):3d}K ({int(T_k-273):3d}C) |   {m_fm[i]:5.1f}%    |    {m_raw[i]:5.1f}%   |     {m_smni[i]:5.1f}%      |    {m_er[i]:5.2f} pJ    |   {m_es[i]:5.2f} pJ")

plt.figure(figsize=(10, 6))
tc = temps - 273
plt.plot(tc, m_fm, 'r--o', linewidth=2, label='Standard FM-MRAM-SNN (Crosstalk + Thermal Leakage)')
plt.fill_between(tc, np.clip(m_fm - s_fm, 0, 100), np.clip(m_fm + s_fm, 0, 100), color='red', alpha=0.12)

plt.plot(tc, m_raw, 'b-.^', linewidth=2, label='Raw Antiferromagnetic Mn3SnN-SNN (Fixed Threshold)')
plt.fill_between(tc, np.clip(m_raw - s_raw, 0, 100), np.clip(m_raw + s_raw, 0, 100), color='blue', alpha=0.12)

plt.plot(tc, m_smni, 'g-s', linewidth=2.8, label='SMNI: Mn3SnN + Metabolic Threshold Homeostasis')
plt.fill_between(tc, np.clip(m_smni - s_smni, 0, 100), np.clip(m_smni + s_smni, 0, 100), color='green', alpha=0.15)

plt.axvline(TN_MN3SNN - 273, color='gray', linestyle=':', linewidth=1.5, label='Mn3SnN Neel Temperature (~147°C / 420 K)')
plt.title('Thermal Leakage & Dipole Crosstalk Benchmark of Spintronic SNNs (15-Seed Monte Carlo)', fontsize=10.5)
plt.xlabel('Operating Chip Temperature (°C)')
plt.ylabel('Spiking Pattern Classification Accuracy (% ± 1 SD)')
plt.ylim(20, 103)
plt.grid(True, alpha=0.3); plt.legend(loc='lower left'); plt.tight_layout()
plt.savefig('smni_thermal_benchmark.png', dpi=160)
print("\nDone! Final benchmark plot saved: C:\\Frankenstein_SMNI\\smni_thermal_benchmark.png")
