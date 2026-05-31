import json
from pathlib import Path
from datetime import datetime, date

BASE_DIR = Path(__file__).parent.parent


def carregar_json(caminho_relativo: str, padrao=None):
    """Carrega arquivo JSON, retorna padrão se não existir."""
    if padrao is None:
        padrao = []
    caminho = BASE_DIR / caminho_relativo
    try:
        if caminho.exists():
            with open(caminho, "r", encoding="utf-8") as f:
                return json.load(f)
    except (json.JSONDecodeError, IOError):
        pass
    return padrao


def salvar_json(caminho_relativo: str, dados):
    """Salva dados em arquivo JSON."""
    caminho = BASE_DIR / caminho_relativo
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2, default=str)


def hoje_iso() -> str:
    return date.today().isoformat()


def formatar_data(data_str: str) -> str:
    try:
        d = date.fromisoformat(data_str)
        return d.strftime("%d/%m/%Y")
    except Exception:
        return data_str


def formatar_data_hora(dt_str: str) -> str:
    try:
        dt = datetime.fromisoformat(dt_str)
        return dt.strftime("%d/%m/%Y %H:%M")
    except Exception:
        return dt_str


def calcular_idade(nascimento_str: str) -> int | None:
    try:
        nasc = date.fromisoformat(nascimento_str)
        hoje = date.today()
        return hoje.year - nasc.year - ((hoje.month, hoje.day) < (nasc.month, nasc.day))
    except Exception:
        return None


def nota_para_emoji(nota: int, invertido: bool = False) -> str:
    """Converte nota 0-10 para emoji representativo."""
    if invertido:
        if nota <= 3:
            return "🟢"
        elif nota <= 6:
            return "🟡"
        else:
            return "🔴"
    else:
        if nota >= 8:
            return "🟢"
        elif nota >= 5:
            return "🟡"
        else:
            return "🔴"


def nota_para_cor(nota: int, invertido: bool = False) -> str:
    if invertido:
        if nota <= 3:
            return "normal"
        elif nota <= 6:
            return "off"
        else:
            return "inverse"
    else:
        if nota >= 8:
            return "normal"
        elif nota >= 5:
            return "off"
        else:
            return "inverse"


FRASES_DIA = [
    "Eu cuido do que é meu e libero o que não controlo.",
    "Minha casa merece paz, clareza e respeito.",
    "Nem toda falta de atitude do outro é falta de amor por mim.",
    "Eu posso pedir com clareza sem explodir.",
    "Hoje eu escolho responder com calma.",
    "Progresso, não perfeição.",
    "Eu não preciso resolver tudo hoje. Preciso dar o próximo passo.",
    "Respirar antes de reagir é um ato de força, não de fraqueza.",
    "O que eu planto hoje em mim, colho amanhã na minha família.",
    "Pequenos momentos de cuidado fazem grandes diferenças.",
    "Meu bem-estar importa tanto quanto o de quem eu amo.",
    "Hoje eu escolho presença em vez de preocupação.",
    "Sou responsável pelo meu humor. Posso mudar minha perspectiva.",
    "Descanso não é preguiça. É necessidade.",
    "O que não combino hoje vira cobranças amanhã. Vou comunicar com calma.",
    "Eu mereço momentos só meus.",
    "Cada dia recomeçado é uma nova chance.",
    "Família se constrói com presença, paciência e amor.",
    "Eu posso discordar sem machucar.",
    "Meu cansaço merece atenção, não julgamento.",
    "O que está pesado pode ser aliviado. Às vezes basta pedir ajuda.",
    "Gratidão não resolve tudo, mas muda o ângulo de tudo.",
]


def frase_do_dia() -> str:
    dia_do_ano = date.today().timetuple().tm_yday
    return FRASES_DIA[dia_do_ano % len(FRASES_DIA)]
