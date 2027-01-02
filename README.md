# Tsiveriotis-Fernandes Convertible Bond Tree Pricer (`convertible-bond-tree-pricer`)

> **Beginner-Friendly Bilingual Guide (English Primary + 中文详解)**  
> A **zero-dependency pure-Python** convertible bond pricer implementing the **Tsiveriotis-Fernandes (1998)** binomial tree splitting equity value (discounted at $r$) from cash-only credit value (discounted at $r + s$), with issuer call, investor put, bond floor, parity, equity delta, and CS01.  
> 零依赖纯 Python **可转债二叉树定价引擎（Tsiveriotis-Fernandes 模型）**：分离转股期权与纯债信用折现，精确处理赎回/回售条款，输出纯债底、转股平价、Delta 与信用利差敏感度 CS01。

---

## Step-by-Step Quickstart | 零基础分步运行指南

```bash
git clone https://github.com/TurkeyKai/convertible-bond-tree-pricer.git
cd convertible-bond-tree-pricer
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m conv_bond --lm-studio --report docs/sample_cb_report.html
open docs/sample_cb_report.html
```

---

## Step-by-Step Beginner Walkthrough (EN + 中文详解)

1. **Step 1 — Split Equity vs. Credit Cash Flows (Tsiveriotis-Fernandes 双折现因子)**  
   If the issuer defaults, shares can still be issued (zero default risk -> discount equity component at $r$), whereas cash coupons/redemption carry default risk (discount cash component at $r + s$).
2. **Step 2 — Enforce Issuer Call & Investor Put Boundaries (嵌套赎回与回售边界)**  
   At every tree node, the issuer can call at `max(call_price, parity)` while the investor can put or convert at `max(val, parity, put_price)`.
3. **Step 3 — Compute Equity Delta & Credit CS01 (`price_convertible_bond`) (计算股性 Delta 与债性 CS01)**  
   Size your delta-neutral convertible-arbitrage short stock hedge and measure credit spread sensitivity.
4. **Step 4 — Local LM Studio Convertible Arbitrage Brief (`--lm-studio`) (本地 LM Studio 可转债套利简报)**  
   Pass `--lm-studio` to query your local LM Studio server (`http://localhost:1234/v1/chat/completions`) for a convertible-arb desk memo, with automatic offline deterministic fallback.

---

## Author | 作者

**Kai Teng (滕凯)** — Honours B.Sc. Specialist in Actuarial Science, University of Toronto · SOA Affiliate Member · [Portfolio](https://turkeykai.github.io)
