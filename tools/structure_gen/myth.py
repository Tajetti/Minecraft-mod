"""O Mito Primordial, em 5 capítulos: um livro escrito guardado em cada vila tribal.

Edite o texto aqui e rode de novo os build_*_village.py para atualizar os livros.
Cada parágrafo vira um bloco do livro; as páginas são montadas sozinhas (o jogo cabe ~200
caracteres por página).
"""
import json

from structure_builder import byte

# village script name -> (book title, author, chapter title, paragraphs)
CHAPTERS = {
    "savanna_village": ("Mito I: Os Gigantes do Céu", "Tribo de Urak", "I. Os Gigantes do Céu", [
        "Antes das tribos, o céu tinha donos. Eram os Gigantes do Céu, e nada se movia sem eles.",
        "Ohr, o Olho Ardente, abria o dia. Mahra, a Mãe-Noite, o fechava. Brakka, o Pai-Fogo, guardava o "
        "calor no fundo das montanhas. Grondu, o Que-Ruge, mandava a chuva e o trovão.",
        "Os homens viviam no frio e no escuro, comendo cru, escondidos dos lobos.",
        "Então veio Urak, o caçador. Subiu a montanha de Brakka enquanto o Gigante dormia e roubou uma brasa "
        "do primeiro fogo.",
        "Desceu com ela na mão, queimando a própria pele, e acendeu a primeira fogueira das tribos.",
        "Os Gigantes acordaram com o cheiro da fumaça. E a guerra começou.",
        "Esta é a primeira de cinco partes. As outras estão com as tribos do Sol, da Lua, do Fogo e do Trovão.",
    ]),
    "desert_village": ("Mito II: O Olho Ardente", "Tribo de Ohr", "II. O Olho Ardente", [
        "Ohr foi o primeiro a se vingar. Abriu seu olho sobre as terras e não o fechou mais.",
        "Os rios secaram, a grama virou areia, e o deserto nasceu daquele olhar.",
        "A tribo das areias aprendeu a viver de sombra: cavou poços, ergueu paredes de barro e caminhou só à noite.",
        "Foi uma menina da tribo quem poliu uma pedra de sílex até ela brilhar como água. Quando o Gigante se "
        "inclinou para ver o próprio reflexo, ela o prendeu dentro da pedra.",
        "Assim nasceu a Pedra-Totem do Sol. Dizem que ela repousa num círculo de pedras, onde a sombra do "
        "meio-dia não toca o chão.",
    ]),
    "snow_village": ("Mito III: A Mãe-Noite", "Tribo de Mahra", "III. A Mãe-Noite", [
        "Quando Ohr caiu, Mahra cobriu o céu com seu manto. Veio a noite que não acabava, e com ela a neve.",
        "Contamos mil invernos seguidos. Por isso a chamamos de Guerra de Mil Invernos.",
        "Nossos avós sobreviveram juntos, em casas compridas, ao redor do fogo de Urak. Enquanto um dormia, "
        "outro cantava, para que a chama nunca apagasse.",
        "Mahra, que nunca tinha ouvido uma canção, desceu para escutar. Adormeceu entre os pinheiros, e os "
        "caçadores a prenderam com o próprio canto.",
        "A Pedra-Totem da Lua ficou guardada numa caverna, entre as pinturas dos que vieram antes.",
    ]),
    "mesa_village": ("Mito IV: O Pai-Fogo", "Tribo de Brakka", "IV. O Pai-Fogo", [
        "Brakka queria seu fogo de volta. Rachou as montanhas e fez a terra sangrar pedra derretida.",
        "As rochas vermelhas do cânion são as cicatrizes dessa fúria.",
        "A tribo do cânion não fugiu. Cavou canais nas rochas e trouxe o rio até a boca do vulcão. Quando a "
        "água encontrou o fogo, o vapor subiu tão alto que cegou o Gigante.",
        "Enquanto ele tossia fumaça, os guerreiros pintados de ocre entraram em seu peito e arrancaram a brasa "
        "que era seu coração.",
        "A Pedra-Totem do Calor ainda queima, dizem, no fundo de um vulcão adormecido.",
    ]),
    "tribal_village": ("Mito V: O Sem-Rosto", "Tribo de Grondu", "V. O Que-Ruge e o Sem-Rosto", [
        "O último a lutar foi Grondu. Seus gritos derrubavam árvores e sua chuva afogava aldeias inteiras.",
        "A tribo da selva subiu nas copas mais altas, onde o trovão nasce, e esperou o Gigante gritar. Quando "
        "ele abriu a boca, os caçadores lançaram lá dentro as lanças de pedra.",
        "O rugido partiu uma montanha ao meio, e dentro dela ficou a Pedra-Totem do Trovão.",
        "Mas havia um quinto Gigante. Ninguém via seu rosto, porque ele não tinha rosto: Skaal, o Sem-Rosto, "
        "senhor do que fica embaixo de tudo.",
        "Skaal nunca foi vencido. Urak lutou com ele sozinho e arrancou-lhe um dente antes de cair. Ferido, "
        "Skaal desceu para as Profundezas, e lá espera.",
        "Os anciãos dizem: quem juntar as quatro Pedras-Totem num só altar abrirá o caminho até ele.",
    ]),
}

PAGE_CHARS = 200


def _pages(chapter_title, paragraphs):
    """Greedy pagination: paragraphs are kept whole when they fit, long ones are split by words."""
    pages, current = [], ""
    for para in paragraphs:
        chunk = para
        while chunk:
            room = PAGE_CHARS - len(current) - (2 if current else 0)
            if len(chunk) <= room:
                current = f"{current}\n\n{chunk}" if current else chunk
                chunk = ""
            elif current:
                pages.append(current)
                current = ""
            else:
                cut = chunk.rfind(" ", 0, PAGE_CHARS)
                pages.append(chunk[:cut])
                chunk = chunk[cut + 1:]
        # each paragraph starts fresh when the page is getting full
    if current:
        pages.append(current)
    first = [{"text": chapter_title + "\n\n", "bold": True}, {"text": pages[0]}]
    out = [json.dumps(first, ensure_ascii=False)]
    out += [json.dumps({"text": p}, ensure_ascii=False) for p in pages[1:]]
    return out


def myth_book(village):
    """The written book (1.20.1 item stack) with the chapter kept by this village."""
    title, author, chapter_title, paragraphs = CHAPTERS[village]
    assert len(title) <= 32, title
    return {"id": "minecraft:written_book", "Count": byte(1), "tag": {
        "title": title, "author": author, "generation": 0, "resolved": byte(1),
        "pages": _pages(chapter_title, paragraphs),
    }}


def put_myth_book(s, village, prefer="Amuleto"):
    """Puts the village's chapter in the chest that also keeps the amulet (or the first chest)."""
    chests = []
    for pos in sorted(s.positions()):
        name, _ = s.get_block(*pos)
        entity = s._blocks[pos][2]
        if name == "minecraft:chest" and entity:
            names = [i.get("tag", {}).get("display", {}).get("Name", "") for i in entity["Items"]]
            chests.append((not any(prefer in n for n in names), pos, entity))
    chests.sort(key=lambda c: c[0])
    _, pos, entity = chests[0]
    used = {i["Slot"][1] for i in entity["Items"]}
    slot = next(i for i in range(27) if i not in used)
    book = myth_book(village)
    book["Slot"] = byte(slot)
    entity["Items"].append(book)
    entity["Items"].sort(key=lambda i: i["Slot"][1])
    return pos
