"""Q107: o cache da leitura das pastas (cache-leitura.pickle) não pode sobreviver a uma atualização do AutoCOR nem
ignorar uma confirmação do Resolver."""
import pickle
from dataclasses import fields

from sgcor_renov.config import carregar
from sgcor_renov.estado import Ajuste
from sgcor_renov.ui import leitor


def test_cache_da_leitura_e_descartado_quando_o_autocor_atualiza(tmp_path, monkeypatch):
    # caso real: operadores na 1.2.7 continuavam vendo "Acordo não encontrado" na VEREDAS (leitura da versão antiga)
    arq = tmp_path / "cache-leitura.pickle"
    monkeypatch.setattr(leitor, "VERSAO", "1.2.6")
    antigo = leitor.Leitor(carregar(), arq)
    antigo._cache = {tmp_path / "VEREDAS": ((), (), "caso lido pela 1.2.6")}
    antigo._salvar_cache()
    assert leitor.Leitor(carregar(), arq)._cache                       # mesma versão: aproveita
    monkeypatch.setattr(leitor, "VERSAO", "1.2.8")
    assert leitor.Leitor(carregar(), arq)._cache == {}                 # versão nova: relê tudo
    assert pickle.loads(arq.read_bytes())["casos"]                     # (o arquivo só é trocado ao salvar)


def test_toda_confirmacao_do_resolver_muda_a_chave_do_cache():
    # antes a chave era escrita à mão e não tinha a troca de seguradora (Q102): confirmar não relia a pasta
    assert leitor.chave_do_ajuste(None) == ()
    base = leitor.chave_do_ajuste(Ajuste())
    for f in fields(Ajuste):
        valor = True if f.type in ("bool", bool) else ("x" if "str" in str(f.type) else 6)
        mudado = Ajuste(**{f.name: valor})
        assert leitor.chave_do_ajuste(mudado) != base, f.name
    assert leitor.chave_do_ajuste(Ajuste(troca_seguradora=True)) != base
