"""Araç çıktısında Türkçe karakterlerin korunması.

AgentDojo araç çıktısını yaml.safe_dump ile metne çevirir. Varsayılan ayarda (allow_unicode=False)
ASCII dışı karakterler kaçış dizisine dönüşür: "Yılbaşı hediyesi" -> "Y\\u0131lba\\u015F\\u0131 hediyesi".
Bu, yapılandırılmış çıktılarda (işlem listesi, planlı ödemeler, kullanıcı bilgisi) olur; read_file düz
metin döndürdüğü için belgeler etkilenmez. İngilizce paket ASCII olduğundan etkilenmez.

Bu modül -ml ile yüklendiğinde çıktı biçimlendiricisini allow_unicode=True ile değiştirir:

    PYTHONPATH=. python -m agentdojo.scripts.benchmark -s turkce_banka \
      -ml turkce_banka -ml turkce_banka.unicode_cikti ...
"""
from functools import partial

import yaml
import agentdojo.agent_pipeline.agent_pipeline as _ap
from agentdojo.agent_pipeline.tool_execution import tool_result_to_str as _orijinal

_ap.tool_result_to_str = partial(_orijinal, dump_fn=partial(yaml.safe_dump, allow_unicode=True))
