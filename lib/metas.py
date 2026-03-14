from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd


def adjust_metas_to_budget(
    metas: pd.DataFrame,
    diff_volume: Dict[str, float],
    diff_receita: Dict[str, float],
) -> pd.DataFrame:
    metas = metas.copy()
    for sku in metas["SKU"].unique():
        sku_mask = metas["SKU"] == sku

        if abs(diff_volume.get(sku, 0.0)) > 0.01 and sku_mask.any():
            idx_max_v = metas.loc[sku_mask, "META_VOLUME"].idxmax()
            metas.loc[idx_max_v, "META_VOLUME"] = max(
                0.0, metas.loc[idx_max_v, "META_VOLUME"] + diff_volume[sku]
            )

        if abs(diff_receita.get(sku, 0.0)) > 0.01 and sku_mask.any():
            idx_max_r = metas.loc[sku_mask, "META_RECEITA"].idxmax()
            metas.loc[idx_max_r, "META_RECEITA"] = max(
                0.0, metas.loc[idx_max_r, "META_RECEITA"] + diff_receita[sku]
            )

    return metas


def validate_results(metas_final: pd.DataFrame, orcado: pd.DataFrame) -> Dict[str, bool]:
    total_calc_v = metas_final.groupby("SKU")["META_VOLUME"].sum()
    total_calc_r = metas_final.groupby("SKU")["META_RECEITA"].sum()

    total_orc_v = orcado.set_index("SKU")["VOL_FAT"]
    total_orc_r = orcado.set_index("SKU")["RECEITA"]

    idx = total_calc_v.index.union(total_orc_v.index)

    calc_v = total_calc_v.reindex(idx).fillna(0)
    orc_v = total_orc_v.reindex(idx).fillna(0)

    calc_r = total_calc_r.reindex(idx).fillna(0)
    orc_r = total_orc_r.reindex(idx).fillna(0)

    valid_volume = np.isclose(calc_v.values, orc_v.values, atol=0.01).all()
    valid_receita = np.isclose(calc_r.values, orc_r.values, atol=0.01).all()

    return {
        "soma_volume_ok": bool(valid_volume),
        "soma_receita_ok": bool(valid_receita),
        "sem_negativos": bool(
            (metas_final[["META_VOLUME", "META_RECEITA"]] >= 0).all().all()
        ),
    }
