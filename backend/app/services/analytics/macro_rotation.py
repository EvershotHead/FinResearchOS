"""Macro rotation signal service"""
import numpy as np
import pandas as pd
from typing import Optional


class MacroRotationService:
    """Generate rotation signals based on macro state"""

    def generate_signals(
        self,
        latest_scores: dict,
        latest_regime: dict,
        asset_performance_by_regime: list[dict],
    ) -> list[dict]:
        """
        Generate rotation signals for asset classes.

        Args:
            latest_scores: Latest macro scores
            latest_regime: Latest regime classification
            asset_performance_by_regime: Historical performance by regime

        Returns:
            List of rotation signals
        """
        signals = []

        # Extract scores with defaults
        growth_score = latest_scores.get("growth_score") or 50
        inflation_score = latest_scores.get("inflation_score") or 50
        liquidity_score = latest_scores.get("liquidity_score") or 50
        credit_score = latest_scores.get("credit_score") or 50
        macro_score = latest_scores.get("macro_score") or 50

        # Extract regime
        gi_regime = latest_regime.get("growth_inflation_regime", "unknown")
        cl_regime = latest_regime.get("credit_liquidity_regime", "unknown")

        # Equity signal
        equity_score, equity_signal, equity_reason = self._equity_signal(
            growth_score, liquidity_score, credit_score, gi_regime
        )
        signals.append({
            "asset_class": "equity",
            "score": equity_score,
            "signal": equity_signal,
            "reason": equity_reason,
            "supporting_indicators": ["growth_score", "liquidity_score", "credit_score"],
        })

        # Bond signal
        bond_score, bond_signal, bond_reason = self._bond_signal(
            inflation_score, liquidity_score, gi_regime
        )
        signals.append({
            "asset_class": "bond",
            "score": bond_score,
            "signal": bond_signal,
            "reason": bond_reason,
            "supporting_indicators": ["inflation_score", "liquidity_score"],
        })

        # Commodity signal
        commodity_score, commodity_signal, commodity_reason = self._commodity_signal(
            growth_score, inflation_score, gi_regime
        )
        signals.append({
            "asset_class": "commodity",
            "score": commodity_score,
            "signal": commodity_signal,
            "reason": commodity_reason,
            "supporting_indicators": ["growth_score", "inflation_score"],
        })

        # Gold signal
        gold_score, gold_signal, gold_reason = self._gold_signal(
            macro_score, inflation_score, gi_regime
        )
        signals.append({
            "asset_class": "gold",
            "score": gold_score,
            "signal": gold_signal,
            "reason": gold_reason,
            "supporting_indicators": ["macro_score", "inflation_score"],
        })

        # Cash signal
        cash_score, cash_signal, cash_reason = self._cash_signal(
            macro_score, gi_regime
        )
        signals.append({
            "asset_class": "cash",
            "score": cash_score,
            "signal": cash_signal,
            "reason": cash_reason,
            "supporting_indicators": ["macro_score"],
        })

        return signals

    def _equity_signal(
        self,
        growth_score: float,
        liquidity_score: float,
        credit_score: float,
        regime: str,
    ) -> tuple[float, str, str]:
        """Generate equity signal."""
        score = 0
        reasons = []

        # Growth factor
        if growth_score > 60:
            score += 30
            reasons.append("增长评分处于较高分位")
        elif growth_score < 40:
            score -= 20
            reasons.append("增长评分偏弱")

        # Liquidity factor
        if liquidity_score > 60:
            score += 25
            reasons.append("流动性环境宽松")
        elif liquidity_score < 40:
            score -= 20
            reasons.append("流动性环境偏紧")

        # Credit factor
        if credit_score > 60:
            score += 20
            reasons.append("信用环境扩张")
        elif credit_score < 40:
            score -= 15
            reasons.append("信用环境收缩")

        # Regime adjustment
        if regime == "recovery":
            score += 15
            reasons.append("复苏阶段权益类资产历史上相对占优")
        elif regime == "recession":
            score -= 15
            reasons.append("衰退阶段权益类资产历史上相对承压")

        # Determine signal
        if score >= 30:
            signal = "positive"
        elif score <= -20:
            signal = "negative"
        else:
            signal = "neutral"

        reason = "。".join(reasons) + "。" if reasons else "综合指标表现中性。"
        return float(score), signal, reason

    def _bond_signal(
        self,
        inflation_score: float,
        liquidity_score: float,
        regime: str,
    ) -> tuple[float, str, str]:
        """Generate bond signal."""
        score = 0
        reasons = []

        # Inverse inflation (low inflation is good for bonds)
        if inflation_score < 40:
            score += 30
            reasons.append("通胀压力温和，有利于债券")
        elif inflation_score > 60:
            score -= 25
            reasons.append("通胀压力上升，不利于债券")

        # Liquidity
        if liquidity_score > 60:
            score += 25
            reasons.append("流动性宽松支撑债券")
        elif liquidity_score < 40:
            score -= 20
            reasons.append("流动性偏紧压制债券")

        # Regime
        if regime in ["recession", "stagflation"]:
            score += 10
            reasons.append("经济下行阶段债券相对避险")
        elif regime == "overheat":
            score -= 10
            reasons.append("经济过热阶段债券承压")

        if score >= 30:
            signal = "positive"
        elif score <= -20:
            signal = "negative"
        else:
            signal = "neutral"

        reason = "。".join(reasons) + "。" if reasons else "综合指标表现中性。"
        return float(score), signal, reason

    def _commodity_signal(
        self,
        growth_score: float,
        inflation_score: float,
        regime: str,
    ) -> tuple[float, str, str]:
        """Generate commodity signal."""
        score = 0
        reasons = []

        # Growth (demand)
        if growth_score > 60:
            score += 25
            reasons.append("增长动能强劲，支撑商品需求")
        elif growth_score < 40:
            score -= 20
            reasons.append("增长动能偏弱，商品需求承压")

        # Inflation (supply/cost)
        if inflation_score > 60:
            score += 20
            reasons.append("通胀上行阶段商品通常受益")
        elif inflation_score < 40:
            score -= 10
            reasons.append("通胀温和，商品上涨动力有限")

        # Regime
        if regime == "overheat":
            score += 20
            reasons.append("过热阶段商品历史上表现相对较强")
        elif regime == "stagflation":
            score += 10
            reasons.append("滞胀阶段商品具有一定抗通胀属性")
        elif regime == "recession":
            score -= 20
            reasons.append("衰退阶段商品需求承压")

        if score >= 30:
            signal = "positive"
        elif score <= -20:
            signal = "negative"
        else:
            signal = "neutral"

        reason = "。".join(reasons) + "。" if reasons else "综合指标表现中性。"
        return float(score), signal, reason

    def _gold_signal(
        self,
        macro_score: float,
        inflation_score: float,
        regime: str,
    ) -> tuple[float, str, str]:
        """Generate gold signal."""
        score = 0
        reasons = []

        # Uncertainty/hedge demand
        if macro_score < 40:
            score += 25
            reasons.append("宏观不确定性上升，黄金避险需求增加")
        elif macro_score > 60:
            score += 5
            reasons.append("宏观环境稳定，黄金配置价值有限")

        # Inflation hedge
        if inflation_score > 60:
            score += 20
            reasons.append("通胀压力上升，黄金具有抗通胀属性")
        elif inflation_score < 40:
            score -= 5
            reasons.append("通胀温和，黄金抗通胀需求有限")

        # Regime
        if regime in ["stagflation", "recession"]:
            score += 15
            reasons.append("经济下行或滞胀阶段黄金通常表现较好")

        if score >= 30:
            signal = "positive"
        elif score <= -10:
            signal = "negative"
        else:
            signal = "neutral"

        reason = "。".join(reasons) + "。" if reasons else "综合指标表现中性。"
        return float(score), signal, reason

    def _cash_signal(
        self,
        macro_score: float,
        regime: str,
    ) -> tuple[float, str, str]:
        """Generate cash signal."""
        score = 0
        reasons = []

        # Defensive positioning
        if macro_score < 40:
            score += 30
            reasons.append("宏观环境偏弱，现金防御价值上升")
        elif macro_score > 60:
            score -= 10
            reasons.append("宏观环境向好，现金持有机会成本上升")

        # Regime
        if regime == "recession":
            score += 20
            reasons.append("衰退阶段现金避险属性凸显")
        elif regime == "recovery":
            score -= 15
            reasons.append("复苏阶段现金持有机会成本较高")

        if score >= 25:
            signal = "positive"
        elif score <= -15:
            signal = "negative"
        else:
            signal = "neutral"

        reason = "。".join(reasons) + "。" if reasons else "综合指标表现中性。"
        return float(score), signal, reason
