"""
All words the Release Board shows, in one place, in English and European Portuguese.

Owners (from the roadmap):
  * scenarios, evidence cards and per-actor wording ......... André (5), with José (R1) and Diogo (R3)
  * consent / GDPR text ...................................... Diogo (4)
  * profiling questions (the <=5 best Poll 1 items) .......... Gustavo (3)
  * layout of all of it (this file's structure, the UI) ...... Nuno (6)

Everything below is a DRAFT written so the prototype runs end to end. Edit the
strings freely: the UI reads this file and never hard-codes text.

Rules that keep the data comparable:
  * Option IDs (the dict keys) must not change once the demo is live.
    Change the label, never the key.
  * The same option IDs are shown to every group. Only the *question* framing
    changes per group (roadmap §"Different views per actor").
  * Every evidence card carries a source type, the source and its date, and the
    date the claim was last checked.
"""

APP_VERSION = "0.10-ui-prototype"
FACTS_CHECKED = "2026-12-06"  # put the date of the last recheck here
LANGS = ["en", "pt"]          # set to ["en"] to ship English only

# --------------------------------------------------------------------------------------
# Source types: the tag on every evidence card
# --------------------------------------------------------------------------------------
SOURCE_TYPES = {
    "regulator": {"en": "Regulator document", "pt": "Documento de regulador"},
    "approval":  {"en": "Agency account of approval", "pt": "Explicação oficial da aprovação"},
    "corporate": {"en": "Corporate claim", "pt": "Afirmação da empresa"},
    "court":     {"en": "Court / litigation record", "pt": "Processo judicial"},
    "news":      {"en": "News report", "pt": "Notícia"},
}

# --------------------------------------------------------------------------------------
# Generic UI strings
# --------------------------------------------------------------------------------------
UI = {
    "kicker": {"en": "Artificial Intelligence and Society · Group CS10",
               "pt": "Inteligência Artificial e Sociedade · Grupo CS10"},
    "brand": {"en": "Release Board", "pt": "Release Board"},
    "step": {"en": "Step {i} of {n}", "pt": "Passo {i} de {n}"},
    "next": {"en": "Next", "pt": "Seguinte"},
    "start": {"en": "Start", "pt": "Começar"},
    "join": {"en": "Take your seat on the board", "pt": "Toma o teu lugar no júri"},
    "submit": {"en": "Submit my decision", "pt": "Submeter a minha decisão"},
    "source": {"en": "Source", "pt": "Fonte"},
    "checked": {"en": "checked", "pt": "verificado a"},
    "event": {"en": "Event", "pt": "Acontecimento"},
    "pick_up_to_two": {"en": "Pick one or two.", "pt": "Escolhe uma ou duas."},
    "pick_one": {"en": "Pick one.", "pt": "Escolhe uma."},
    "too_many": {"en": "Two at most: unselect one to continue.",
                 "pt": "No máximo duas: retira uma para continuar."},
    "need_answer": {"en": "Answer both questions to continue.",
                    "pt": "Responde às duas perguntas para continuar."},
    "need_all": {"en": "Answer every question to continue.", "pt": "Responde a todas as perguntas para continuar."},
    "save_failed": {"en": "We couldn't save your answers just now. Please press the button again in a moment.",
                    "pt": "Não conseguimos guardar as tuas respostas agora. Carrega outra vez no botão daqui a pouco."},
    "need_consent": {"en": "Tick the box to start.", "pt": "Marca a caixa para começar."},
    "your_decision": {"en": "Your decision", "pt": "A tua decisão"},
    "language": {"en": "Language", "pt": "Idioma"},
    "sample_banner": {"en": "SAMPLE DATA: invented plays for testing the layout. Not results.",
                      "pt": "DADOS DE EXEMPLO: jogadas inventadas para testar o layout. Não são resultados."},
}

# Decision options, shared by every round. Keys are stored in the data.
DECISIONS = {
    "approve":    {"en": "Approve", "pt": "Aprovar", "glyph": "✓"},
    "conditions": {"en": "Approve with conditions", "pt": "Aprovar com condições", "glyph": "◐"},
    "block":      {"en": "Block", "pt": "Bloquear", "glyph": "✕"},
}
# The final question uses the same keys with yes/no wording.
FINAL_DECISIONS = {
    "approve":    {"en": "Yes", "pt": "Sim", "glyph": "✓"},
    "conditions": {"en": "Yes, with conditions", "pt": "Sim, com condições", "glyph": "◐"},
    "block":      {"en": "No", "pt": "Não", "glyph": "✕"},
}

# --------------------------------------------------------------------------------------
# Landing + consent  (DRAFT: Diogo finalises the consent / GDPR wording)
# --------------------------------------------------------------------------------------
LANDING = {
    "title": {"en": "Would you let it on Portuguese roads?",
              "pt": "Deixavas isto circular nas estradas portuguesas?"},
    "lede": {
        "en": ("Tesla's camera-only “Full Self-Driving (Supervised)” is under US investigation for "
               "crashes in sun glare, fog and dust, and was approved in the Netherlands. "
               "Sit on the Release Board: weigh the evidence, round by round, and decide."),
        "pt": ("O “Full Self-Driving (Supervised)” da Tesla, que só usa câmaras, está a ser investigado "
               "nos EUA por acidentes com sol baixo, nevoeiro e poeira, e foi aprovado nos Países Baixos. "
               "Senta-te no Release Board: avalia as provas, ronda a ronda, e decide."),
    },
    "facts": {"en": ["≈ 5 minutes", "Anonymous", "18+"],
              "pt": ["≈ 5 minutos", "Anónimo", "18+"]},
    "consent_title": {"en": "Before you start", "pt": "Antes de começares"},
    "consent": {
        "en": [
            "This is a student project for the course Artificial Intelligence and Society.",
            "We store your answers, the group the quiz gave you, your language, which link you came from, the minute you finished and how long you took. No names, emails or IP addresses.",
            "Answers are shown only as anonymous totals in our class presentation and blog post, and are deleted when the course ends.",
            "Nothing is saved until you press the last button, so you can stop at any time.",
            "A short quiz guesses which stakeholder perspective your views are closest to. It is a simple automated rule and can be wrong; that is part of what we study.",
        ],
        "pt": [
            "Este é um projeto de estudantes da unidade curricular Inteligência Artificial e Sociedade.",
            "Guardamos as tuas respostas, o grupo que o questionário te atribuiu, o idioma, a ligação por onde chegaste, o minuto em que terminaste e quanto tempo demoraste. Nada de nomes, emails ou endereços IP.",
            "As respostas só aparecem como totais anónimos na apresentação e no blogue da cadeira, e são apagadas quando a cadeira terminar.",
            "Nada é guardado até carregares no último botão, por isso podes desistir a qualquer momento.",
            "Um pequeno questionário adivinha de que perspetiva estão mais próximas as tuas opiniões. É uma regra automática simples e pode enganar-se; isso faz parte do que estudamos.",
        ],
    },
    "consent_box": {"en": "I am 18 or older and I agree to take part.",
                    "pt": "Tenho 18 anos ou mais e aceito participar."},
}

# --------------------------------------------------------------------------------------
# Profiling: the Poll 1 questions (draft of 26 Nov 2026; Gustavo owns the final wording).
#   Section A, background facts: the reference labels. They never decide the group.
#   Section B, attitude statements on a 1-5 scale: what the group guess reads.
# Keep the keys: they are the CSV columns (a1-a5, b1-b10) and follow Poll 1's numbering.
# --------------------------------------------------------------------------------------
LIKERT = {
    1: {"en": "Strongly disagree", "pt": "Discordo totalmente"},
    2: {"en": "Disagree", "pt": "Discordo"},
    3: {"en": "Neither agree nor disagree", "pt": "Não concordo nem discordo"},
    4: {"en": "Agree", "pt": "Concordo"},
    5: {"en": "Strongly agree", "pt": "Concordo totalmente"},
}

YES_NO = {"yes": {"en": "Yes", "pt": "Sim"}, "no": {"en": "No", "pt": "Não"}}

BACKGROUND = {
    "kicker": {"en": "About you", "pt": "Sobre ti"},
    "title": {"en": "First, five questions about you", "pt": "Primeiro, cinco perguntas sobre ti"},
    "lede": {"en": "Facts about your studies, your work and how you get around. They don't decide your group: we use them to check how well our guess works.",
             "pt": "Factos sobre os teus estudos, o teu trabalho e a forma como te deslocas. Não decidem o teu grupo: servem para vermos se o nosso palpite acerta."},
    "items": {
        "a1": {
            "q": {"en": "Are you currently studying or working in engineering, computer science, or a related technical field?",
                  "pt": "Estudas ou trabalhas atualmente em engenharia, informática ou numa área técnica relacionada?"},
            "options": YES_NO,
        },
        "a2": {
            "q": {"en": "Do you drive a car?", "pt": "Conduzes carro?"},
            "options": {
                "regularly": {"en": "Yes, regularly", "pt": "Sim, regularmente"},
                "occasionally": {"en": "Yes, occasionally", "pt": "Sim, ocasionalmente"},
                "licence_rarely": {"en": "I have a licence but rarely drive", "pt": "Tenho carta, mas raramente conduzo"},
                "no": {"en": "No, I do not drive", "pt": "Não, não conduzo"},
            },
        },
        "a3": {
            "q": {"en": "Which mode of transport do you use most often?",
                  "pt": "Que meio de transporte usas com mais frequência?"},
            "options": {
                "walking": {"en": "Walking", "pt": "A pé"},
                "cycling": {"en": "Cycling", "pt": "Bicicleta"},
                "car_driver": {"en": "Car (driver)", "pt": "Carro (como condutor/a)"},
                "car_passenger": {"en": "Car (passenger)", "pt": "Carro (como passageiro/a)"},
                "public_transport": {"en": "Public transport", "pt": "Transportes públicos"},
                "other": {"en": "Other", "pt": "Outro"},
            },
        },
        "a4": {
            "q": {"en": "Do you study or work in law, public policy, or public administration?",
                  "pt": "Estudas ou trabalhas em direito, políticas públicas ou administração pública?"},
            "options": YES_NO,
        },
        "a5": {
            "q": {"en": "How often do you cycle or walk on roads shared with motor vehicles?",
                  "pt": "Com que frequência andas de bicicleta ou a pé em estradas partilhadas com veículos motorizados?"},
            "options": {
                "daily": {"en": "Daily or almost daily", "pt": "Todos os dias ou quase"},
                "several_weekly": {"en": "Several times a week", "pt": "Várias vezes por semana"},
                "occasionally": {"en": "Occasionally", "pt": "Ocasionalmente"},
                "rarely_never": {"en": "Rarely or never", "pt": "Raramente ou nunca"},
            },
        },
    },
}

PROFILE = {
    "kicker": {"en": "Your views", "pt": "As tuas opiniões"},
    "title": {"en": "Now, ten statements", "pt": "Agora, dez afirmações"},
    "lede": {"en": "How much do you agree? There are no right answers. We use these to guess which perspective your views are closest to.",
             "pt": "Até que ponto concordas? Não há respostas certas. Servem para adivinhar de que perspetiva estão mais próximas as tuas opiniões."},
    "items": {
        "b1": {
            "en": "I trust automated driving systems to make safe decisions in most road situations.",
            "pt": "Confio nos sistemas de condução automatizada para tomarem decisões seguras na maioria das situações na estrada.",
            "short": {"en": "automated driving systems can be trusted to make safe decisions",
                      "pt": "se pode confiar nos sistemas de condução automatizada para tomarem decisões seguras"},
        },
        "b2": {
            "en": "Manufacturers should prove that an automated driving system is safe before it is deployed widely.",
            "pt": "Os fabricantes devem provar que um sistema de condução automatizada é seguro antes de este ser usado em larga escala.",
            "short": {"en": "manufacturers should prove a system is safe before it is deployed widely",
                      "pt": "os fabricantes devem provar que o sistema é seguro antes de ser usado em larga escala"},
        },
        "b3": {
            "en": "Independent testing should be required before automated driving systems are approved.",
            "pt": "Devem ser exigidos testes independentes antes de os sistemas de condução automatizada serem aprovados.",
            "short": {"en": "independent testing should be required before approval",
                      "pt": "devem ser exigidos testes independentes antes da aprovação"},
        },
        "b4": {
            "en": "Innovation in automated driving is worth some additional uncertainty about safety.",
            "pt": "A inovação na condução automatizada justifica alguma incerteza adicional quanto à segurança.",
            "short": {"en": "innovation is worth some extra uncertainty about safety",
                      "pt": "a inovação justifica alguma incerteza adicional quanto à segurança"},
        },
        "b5": {
            "en": "When a supervised driving system fails, the driver should bear most of the responsibility.",
            "pt": "Quando um sistema de condução supervisionada falha, o condutor deve assumir a maior parte da responsabilidade.",
            "short": {"en": "the driver should bear most of the responsibility when a supervised system fails",
                      "pt": "o condutor deve assumir a maior parte da responsabilidade quando um sistema supervisionado falha"},
        },
        "b6": {
            "en": "Manufacturers should be required to share relevant crash and system-performance data with regulators.",
            "pt": "Os fabricantes devem ser obrigados a partilhar com os reguladores os dados relevantes sobre acidentes e sobre o desempenho dos sistemas.",
            "short": {"en": "manufacturers should have to share crash and performance data with regulators",
                      "pt": "os fabricantes devem ser obrigados a partilhar dados de acidentes e de desempenho com os reguladores"},
        },
        "b7": {
            "en": "Automated driving systems should restrict their operation when visibility is poor.",
            "pt": "Os sistemas de condução automatizada devem limitar o seu funcionamento quando a visibilidade é fraca.",
            "short": {"en": "these systems should restrict their operation when visibility is poor",
                      "pt": "estes sistemas devem limitar o funcionamento quando a visibilidade é fraca"},
        },
        "b8": {
            "en": "Drivers can reliably recognise when an automated driving system is reaching its limits.",
            "pt": "Os condutores conseguem perceber com fiabilidade quando um sistema de condução automatizada está a chegar aos seus limites.",
            "short": {"en": "drivers can reliably tell when the system is reaching its limits",
                      "pt": "os condutores conseguem perceber com fiabilidade quando o sistema está a chegar aos limites"},
        },
        "b9": {
            "en": "Clear driver warnings are sufficient to manage most risks associated with supervised automation.",
            "pt": "Avisos claros ao condutor são suficientes para gerir a maioria dos riscos associados à automação supervisionada.",
            "short": {"en": "clear warnings are enough to manage most risks of supervised automation",
                      "pt": "avisos claros chegam para gerir a maioria dos riscos da automação supervisionada"},
        },
        "b10": {
            "en": "Regulators should require additional safety evidence when important system-performance data is unavailable.",
            "pt": "Os reguladores devem exigir provas de segurança adicionais quando não estão disponíveis dados importantes sobre o desempenho do sistema.",
            "short": {"en": "regulators should require more safety evidence when key data is missing",
                      "pt": "os reguladores devem exigir mais provas de segurança quando faltam dados importantes"},
        },
    },
}

# --------------------------------------------------------------------------------------
# Stakeholder groups (decided in the roadmap: 4)
# --------------------------------------------------------------------------------------
GROUPS = {
    "engineer": {
        "label": {"en": "Engineer", "pt": "Engenharia"},
        "as": {"en": "an engineer", "pt": "alguém da engenharia"},
        "lens": {"en": "You judge it by tests and data: what was measured, and how.",
                 "pt": "Julgas pelos testes e pelos dados: o que foi medido, e como."},
    },
    "driver": {
        "label": {"en": "Driver / owner", "pt": "Condutores"},
        "as": {"en": "a driver", "pt": "quem conduz"},
        "lens": {"en": "You judge it from behind the wheel: what it is like to use, and to supervise.",
                 "pt": "Julgas a partir do volante: como é usá-lo e supervisioná-lo."},
    },
    "pedestrian": {
        "label": {"en": "Pedestrian / cyclist", "pt": "Peões e ciclistas"},
        "as": {"en": "a pedestrian or cyclist", "pt": "quem anda a pé ou de bicicleta"},
        "lens": {"en": "You judge it from the kerb and the bike lane: what it means for people outside the car.",
                 "pt": "Julgas a partir do passeio e da ciclovia: o que significa para quem está fora do carro."},
    },
    "regulator": {
        "label": {"en": "Regulator / policy", "pt": "Regulação"},
        "as": {"en": "a regulator", "pt": "quem regula"},
        "lens": {"en": "You judge it by rules and accountability: who has to prove what, and who answers for it.",
                 "pt": "Julgas pelas regras e pela responsabilização: quem tem de provar o quê, e quem responde por isso."},
    },
}

REVEAL = {
    "kicker": {"en": "Based on your views, you see this like", "pt": "Pelas tuas opiniões, vês isto como"},
    "why_lead": {"en": "Strongest signal:", "pt": "Sinal mais forte:"},
    "agreed": {"en": "you agreed that", "pt": "concordaste que"},
    "strongly_agreed": {"en": "you strongly agreed that", "pt": "concordaste totalmente que"},
    "disagreed": {"en": "you disagreed that", "pt": "discordaste que"},
    "strongly_disagreed": {"en": "you strongly disagreed that", "pt": "discordaste totalmente que"},
    "balanced": {"en": "your answers were balanced, so this is the closest match on average.",
                 "pt": "as tuas respostas foram equilibradas, por isso esta é a perspetiva mais próxima em média."},
    "note": {
        "en": "An automated rule chose this label and it can be wrong. It stays as it is: part of our project is studying what happens when a system labels people.",
        "pt": "Foi uma regra automática que escolheu esta etiqueta, e pode estar errada. Fica como está: parte do projeto é estudar o que acontece quando um sistema rotula pessoas.",
    },
}

# --------------------------------------------------------------------------------------
# Rounds  (DRAFT content: André / José / Diogo own the final wording)
# --------------------------------------------------------------------------------------
ROUNDS = [
    {
        "id": "r1",
        "period": "2021–2024",
        "title": {"en": "The sensing choice", "pt": "A escolha dos sensores"},
        "intro": {
            "en": "Tesla bet on cameras alone. When the cameras cannot see well, a “degradation detection” system is supposed to notice and warn the driver.",
            "pt": "A Tesla apostou só em câmaras. Quando as câmaras não veem bem, um sistema de “deteção de degradação” devia reparar e avisar o condutor.",
        },
        "cards": [
            {
                "type": "regulator",
                "event": {"en": "mid-2021", "pt": "meados de 2021"},
                "title": {"en": "Cameras only, since mid-2021", "pt": "Só câmaras, desde meados de 2021"},
                "body": {
                    "en": "Tesla moved from cameras plus radar to cameras only (“Tesla Vision”), then added a degradation detection system, by software update, to warn drivers when the cameras' view is impaired.",
                    "pt": "A Tesla passou de câmaras e radar para apenas câmaras (“Tesla Vision”) e acrescentou, por atualização de software, um sistema de deteção de degradação que avisa o condutor quando a visão das câmaras fica comprometida.",
                },
                "source": {"en": "NHTSA, EA26002 opening résumé", "pt": "NHTSA, abertura da análise EA26002"},
                "date": "2026-03-18",
                "url": "https://static.nhtsa.gov/odi/inv/2026/INOA-EA26002-10023.pdf",
            },
            {
                "type": "regulator",
                "event": "2024-06-28",
                "title": {"en": "A fatal crash, a late report, then an update",
                          "pt": "Um acidente mortal, um relatório tardio e depois uma atualização"},
                "body": {
                    "en": "A fatal crash happened on 28 November 2023. Tesla filed its crash report with NHTSA on 27 June 2024, and began developing an update to degradation detection on 28 June 2024. NHTSA says it does not know when the update was deployed or which cars have it.",
                    "pt": "Um acidente mortal aconteceu a 28 de novembro de 2023. A Tesla entregou o relatório à NHTSA a 27 de junho de 2024 e começou a desenvolver uma atualização à deteção de degradação a 28 de junho de 2024. A NHTSA diz não saber quando foi instalada nem que carros a têm.",
                },
                "note": {"en": "Timing only: no causal link is implied.",
                         "pt": "Só a coincidência de datas: não se sugere relação causal."},
                "source": {"en": "NHTSA, EA26002 opening résumé", "pt": "NHTSA, abertura da análise EA26002"},
                "date": "2026-03-18",
                "url": "https://static.nhtsa.gov/odi/inv/2026/INOA-EA26002-10023.pdf",
            },
            {
                "type": "regulator",
                "event": "2024-10-17",
                "title": {"en": "Four crashes in glare, fog and dust", "pt": "Quatro acidentes com encandeamento, nevoeiro e poeira"},
                "body": {
                    "en": "NHTSA opened an investigation after four crashes with FSD engaged in reduced visibility: sun glare, fog or airborne dust. In one, a pedestrian was killed. About 2.4 million vehicles were covered.",
                    "pt": "A NHTSA abriu uma investigação depois de quatro acidentes com o FSD ligado em visibilidade reduzida: sol de frente, nevoeiro ou poeira no ar. Num deles morreu um peão. A investigação abrangia cerca de 2,4 milhões de veículos.",
                },
                "source": {"en": "NHTSA, PE24031 opening résumé", "pt": "NHTSA, abertura da avaliação PE24031"},
                "date": "2024-10-17",
                "url": "https://static.nhtsa.gov/odi/inv/2024/INOA-PE24031-23232.pdf",
            },
        ],
        "decision_q": {
            "en": "Would you approve camera-only FSD, with degradation detection, for public roads?",
            "pt": "Aprovavas o FSD só com câmaras, com deteção de degradação, para a via pública?",
        },
        "evidence_q": {
            "engineer":   {"en": "What test would convince you the cameras know when they cannot see?",
                           "pt": "Que teste te convenceria de que as câmaras sabem quando não veem?"},
            "driver":     {"en": "What would you need to know before switching it on in fog or low sun?",
                           "pt": "O que precisavas de saber antes de o ligar com nevoeiro ou sol baixo?"},
            "pedestrian": {"en": "What would you need to feel safe crossing in front of one at dusk?",
                           "pt": "O que precisavas para te sentires seguro(a) a atravessar à frente de um ao fim do dia?"},
            "regulator":  {"en": "What would you require before approving it?",
                           "pt": "O que exigirias antes de o aprovar?"},
        },
        "evidence": {
            "indep_tests":   {"en": "Independent tests in glare, fog, dust and at night",
                              "pt": "Testes independentes com encandeamento, nevoeiro, poeira e de noite"},
            "alert_timing":  {"en": "Measured alert times: how early it warns the driver",
                              "pt": "Tempos de alerta medidos: com quanta antecedência avisa o condutor"},
            "crash_data":    {"en": "Crash data broken down by visibility condition",
                              "pt": "Dados de acidentes separados por condição de visibilidade"},
            "redundancy":    {"en": "A second type of sensor (radar or lidar) as backup",
                              "pt": "Um segundo tipo de sensor (radar ou lidar) como reserva"},
            "update_log":    {"en": "A public log of safety updates and which cars got them",
                              "pt": "Um registo público das atualizações de segurança e dos carros que as receberam"},
            "dataset_audit": {"en": "An audit of how much fog and glare data it was trained on",
                              "pt": "Uma auditoria a quantos dados de nevoeiro e encandeamento usou no treino"},
        },
        "what_happened": {
            "en": "March 2026: NHTSA upgraded the probe to an Engineering Analysis (EA26002) covering about 3.2 million vehicles and nine crashes, one of them fatal. Tesla's own analysis said its update “may have affected 3 of the 9”. In July 2026 NHTSA asked Tesla about an internal document titled “Radar Saves Us”; only its title is public.",
            "pt": "Março de 2026: a NHTSA passou a investigação a Análise de Engenharia (EA26002), com cerca de 3,2 milhões de veículos e nove acidentes, um deles mortal. A própria análise da Tesla diz que a atualização pode ter afetado 3 dos 9 acidentes. Em julho de 2026 a NHTSA questionou a Tesla sobre um documento interno intitulado “Radar Saves Us”; só o título é público.",
        },
    },
    {
        "id": "r2",
        "period": "2024–2026",
        "title": {"en": "Warnings and expectations", "pt": "Avisos e expectativas"},
        "intro": {
            "en": "“Supervised” means the driver must take over the moment the system cannot cope. That only works if the warning comes in time, and if the driver knows what the system can and cannot do.",
            "pt": "“Supervisionado” quer dizer que o condutor tem de assumir o controlo assim que o sistema não consegue. Isso só funciona se o aviso chegar a tempo e se o condutor souber o que o sistema faz e não faz.",
        },
        "cards": [
            {
                "type": "regulator",
                "event": "2023–2025",
                "title": {"en": "Warnings came at the last moment", "pt": "Os avisos chegaram no último instante"},
                "body": {
                    "en": "In the crashes NHTSA reviewed, the system did not detect common conditions that impaired the cameras, or alerted the driver only immediately before the crash. In each one it lost track of, or never detected, a vehicle ahead.",
                    "pt": "Nos acidentes analisados pela NHTSA, o sistema não detetou condições comuns que prejudicavam as câmaras, ou só avisou o condutor imediatamente antes do embate. Em todos perdeu ou nunca detetou o veículo da frente.",
                },
                "source": {"en": "NHTSA, EA26002 opening résumé", "pt": "NHTSA, abertura da análise EA26002"},
                "date": "2026-03-18",
                "url": "https://static.nhtsa.gov/odi/inv/2026/INOA-EA26002-10023.pdf",
            },
            {
                "type": "corporate",
                "event": "2026",
                "title": {"en": "What the name says, what the manual says", "pt": "O que diz o nome, o que diz o manual"},
                "body": {
                    "en": "Tesla's support page says the car “will be able to drive itself almost anywhere under your active supervision”. Its manual warns that low light, rain, snow, direct sun or fog “can significantly degrade performance”.",
                    "pt": "A página de apoio da Tesla diz que o carro poderá “conduzir-se sozinho quase em qualquer lado, sob a tua supervisão ativa”. O manual avisa que pouca luz, chuva, neve, sol direto ou nevoeiro “podem degradar significativamente o desempenho” (tradução nossa).",
                },
                "source": {"en": "Tesla, FSD (Supervised) support page and owner's manual",
                           "pt": "Tesla, página de apoio e manual do FSD (Supervised)"},
                "date": "2026-11-26",
                "url": "https://www.tesla.com/support/fsd",
            },
            {
                "type": "regulator",
                "event": "2025-12-16",
                "title": {"en": "California: the names were misleading", "pt": "Califórnia: os nomes eram enganadores"},
                "body": {
                    "en": "The California DMV found Tesla broke state law by misleadingly using “Autopilot” and “Full Self-Driving Capability” in its marketing. Tesla stopped using “Autopilot” in California marketing in February 2026 and avoided a licence suspension.",
                    "pt": "O DMV da Califórnia concluiu que a Tesla violou a lei estadual ao usar de forma enganadora “Autopilot” e “Full Self-Driving Capability” na publicidade. Em fevereiro de 2026 a Tesla deixou de usar “Autopilot” na publicidade na Califórnia e evitou a suspensão da licença.",
                },
                "source": {"en": "California DMV, news releases", "pt": "DMV da Califórnia, comunicados"},
                "date": "2025-12-16",
                "url": "https://www.dmv.ca.gov/portal/news-and-media/news-releases/dmv-finds-tesla-violated-california-state-law/",
            },
        ],
        "decision_q": {
            "en": "Would you approve it with today's warnings and naming?",
            "pt": "Aprovavas o sistema com os avisos e o nome que tem hoje?",
        },
        "evidence_q": {
            "engineer":   {"en": "What would show the warnings come early enough?",
                           "pt": "O que mostraria que os avisos chegam a tempo?"},
            "driver":     {"en": "What would you need to supervise it safely?",
                           "pt": "O que precisavas para o supervisionar em segurança?"},
            "pedestrian": {"en": "What would make you trust that the driver is really watching?",
                           "pt": "O que te faria confiar que o condutor está mesmo atento?"},
            "regulator":  {"en": "What condition would you attach?", "pt": "Que condição imporias?"},
        },
        "evidence": {
            "early_alerts":      {"en": "Tests proving warnings leave time to react",
                                  "pt": "Testes que provem que os avisos dão tempo para reagir"},
            "driver_monitoring": {"en": "Strict driver monitoring: eyes on the road, hands ready",
                                  "pt": "Monitorização rigorosa do condutor: olhos na estrada, mãos prontas"},
            "honest_naming":     {"en": "A name and ads that say “assistance”, not “self-driving”",
                                  "pt": "Nome e publicidade que digam “assistência”, não “condução autónoma”"},
            "user_study":        {"en": "A study of whether real drivers understand its limits",
                                  "pt": "Um estudo sobre se os condutores reais percebem os limites"},
            "odd_limits":        {"en": "It switches itself off in fog, glare or heavy rain",
                                  "pt": "Desliga-se sozinho com nevoeiro, encandeamento ou chuva forte"},
            "training":          {"en": "Mandatory training before first use",
                                  "pt": "Formação obrigatória antes da primeira utilização"},
        },
        "what_happened": {
            "en": "Autumn 2026: Tesla announced on 9 October that the system would be called “Tesla Assisted Driving” in Europe, and the RDW approved the new name on 3 November. The Dutch regulator stressed that the new name does not change how it works: the driver remains responsible.",
            "pt": "Outono de 2026: a 9 de outubro a Tesla anunciou que o sistema passaria a chamar-se “Tesla Assisted Driving” na Europa, e o RDW aprovou o novo nome a 3 de novembro. O regulador neerlandês sublinhou que o novo nome não muda o funcionamento: a responsabilidade continua a ser do condutor.",
        },
    },
    {
        "id": "r3",
        "period": "2026",
        "title": {"en": "Oversight in 2026", "pt": "Supervisão em 2026"},
        "intro": {
            "en": "Two regulators, two answers. The US agency is still investigating; the Dutch agency approved a European version. Portugal has to decide what it will accept.",
            "pt": "Dois reguladores, duas respostas. A agência dos EUA continua a investigar; a agência neerlandesa aprovou uma versão europeia. Portugal tem de decidir o que aceita.",
        },
        "cards": [
            {
                "type": "regulator",
                "event": "2026-03-18",
                "title": {"en": "USA: still under investigation", "pt": "EUA: ainda sob investigação"},
                "body": {
                    "en": "About 3.2 million vehicles, nine crashes, one death. NHTSA warns that Tesla's data and labelling limitations could have led to under-reporting of crashes. The investigation is still open.",
                    "pt": "Cerca de 3,2 milhões de veículos, nove acidentes, uma morte. A NHTSA avisa que limitações nos dados e na etiquetagem da Tesla podem ter levado a acidentes não reportados. A investigação continua aberta.",
                },
                "source": {"en": "NHTSA, EA26002 opening résumé", "pt": "NHTSA, abertura da análise EA26002"},
                "date": "2026-03-18",
                "url": "https://static.nhtsa.gov/odi/inv/2026/INOA-EA26002-10023.pdf",
            },
            {
                "type": "approval",
                "event": "2026-04-10",
                "title": {"en": "Netherlands: approved, partly confidential", "pt": "Países Baixos: aprovado, em parte confidencial"},
                "body": {
                    "en": "The RDW approved the European version after more than 1.5 years of tests on track and on public roads, and says the US and EU versions are “not comparable one-to-one”. It cites strict driver monitoring; some test details stay confidential as commercially sensitive.",
                    "pt": "O RDW aprovou a versão europeia depois de mais de ano e meio de testes em pista e na via pública, e diz que as versões dos EUA e da UE não são diretamente comparáveis. Invoca a monitorização rigorosa do condutor; alguns detalhes dos testes ficam confidenciais por serem comercialmente sensíveis.",
                },
                "source": {"en": "RDW, statements of 10 Apr and 17 Jun 2026", "pt": "RDW, comunicados de 10 abr. e 17 jun. 2026"},
                "date": None,
                "url": "https://www.rdw.nl/en/news/2026/rdw-explanation-of-european-type-approval-tesla-with-provisional-validity-in-the-netherlands",
            },
            {
                "type": "news",
                "event": {"en": "Sep–Nov 2026", "pt": "set.–nov. 2026"},
                "title": {"en": "Europe split, Portugal waiting", "pt": "Europa dividida, Portugal à espera"},
                "body": {
                    "en": "By 20 November 2026 it was allowed in 12 EU countries: the Netherlands plus 11 that recognised its approval. An EU committee meets on 15 December 2026, with a possible vote on EU-wide approval. In September, Portugal's government reportedly declined to recognise the Dutch approval, citing the IMT; in October the IMT said it held no document with that assessment.",
                    "pt": "A 20 de novembro de 2026 era permitido em 12 países da UE: os Países Baixos e mais 11 que reconheceram a aprovação. Um comité da UE reúne a 15 de dezembro de 2026, com possível votação da aprovação para toda a UE. Em setembro, o Governo português terá recusado reconhecer a aprovação neerlandesa, invocando o IMT; em outubro, o IMT disse não ter nenhum documento com essa avaliação.",
                },
                "source": {"en": "Electrek (20 Nov 2026); Electrek / Reuters (25 Nov 2026); Long Range, EVmag (Sep–Oct 2026)",
                           "pt": "Electrek (20 nov. 2026); Electrek / Reuters (25 nov. 2026); Long Range, EVmag (set.–out. 2026)"},
                "date": None,
                "url": "https://electrek.co/2026/11/25/eu-delays-tesla-fsd-vote-december-15-tcmv/",
            },
        ],
        "decision_q": {
            "en": "Would you approve it for Portugal today?",
            "pt": "Aprovavas o sistema para Portugal hoje?",
        },
        "evidence_q": {
            "engineer":   {"en": "What evidence would you ask the RDW to publish?",
                           "pt": "Que provas pedirias ao RDW que publicasse?"},
            "driver":     {"en": "What would Portugal need to tell drivers before allowing it?",
                           "pt": "O que teria Portugal de dizer aos condutores antes de o permitir?"},
            "pedestrian": {"en": "What would Portugal need to guarantee people outside the car?",
                           "pt": "O que teria Portugal de garantir a quem está fora do carro?"},
            "regulator":  {"en": "What condition would you attach to recognition in Portugal?",
                           "pt": "Que condição imporias ao reconhecimento em Portugal?"},
        },
        "evidence": {
            "eu_decision":        {"en": "Wait for the EU-wide decision first",
                                   "pt": "Esperar primeiro pela decisão europeia"},
            "rdw_results":        {"en": "Publication of the RDW test results",
                                   "pt": "Publicação dos resultados dos testes do RDW"},
            "local_tests":        {"en": "Tests in Portuguese conditions: low sun, coastal fog",
                                   "pt": "Testes em condições portuguesas: sol baixo, nevoeiro costeiro"},
            "incident_reporting": {"en": "Mandatory reporting of every incident in Portugal",
                                   "pt": "Comunicação obrigatória de todos os incidentes em Portugal"},
            "review_period":      {"en": "A review after 12 months, with the power to suspend",
                                   "pt": "Uma revisão ao fim de 12 meses, com poder de suspender"},
            "us_outcome":         {"en": "Wait for the outcome of the US investigation",
                                   "pt": "Esperar pelo resultado da investigação nos EUA"},
        },
        "what_happened": {
            "en": "Still open. Portugal has not decided, the US investigation has not concluded, and the EU committee meets on 15 December 2026. Your answers feed our class debate.",
            "pt": "Ainda em aberto. Portugal não decidiu, a investigação nos EUA não terminou e o comité da UE reúne a 15 de dezembro de 2026. As tuas respostas alimentam o nosso debate na aula.",
        },
    },
]

FINAL = {
    "kicker": {"en": "Final decision", "pt": "Decisão final"},
    "title": {"en": "Your call for Portugal", "pt": "A tua decisão para Portugal"},
    "q": {
        "en": "Should FSD (Supervised), “Tesla Assisted Driving” in Europe, be allowed on Portuguese roads?",
        "pt": "O FSD (Supervised), na Europa “Tesla Assisted Driving”, deve ser permitido nas estradas portuguesas?",
    },
    "condition_q": {
        "en": "Whatever you chose: if it were allowed, which single condition would matter most?",
        "pt": "Seja qual for a tua resposta: se fosse permitido, que condição seria a mais importante?",
    },
    "conditions": {
        "indep_testing":      {"en": "Independent testing in Portuguese conditions",
                               "pt": "Testes independentes em condições portuguesas"},
        "clear_alerts":       {"en": "Clearer, earlier driver alerts",
                               "pt": "Avisos ao condutor mais claros e mais cedo"},
        "incident_reporting": {"en": "Mandatory incident reporting",
                               "pt": "Comunicação obrigatória de incidentes"},
        "driver_monitoring":  {"en": "Strict driver monitoring",
                               "pt": "Monitorização rigorosa do condutor"},
        "odd_limits":         {"en": "Operating limits, e.g. off in fog or glare",
                               "pt": "Limites de utilização, p. ex. desligado com nevoeiro ou encandeamento"},
        "post_review":        {"en": "A review after launch, with the power to suspend",
                               "pt": "Uma revisão depois do lançamento, com poder de suspender"},
    },
}

END = {
    "title": {"en": "Your decision is in. Thank you.", "pt": "A tua decisão foi registada. Obrigado!"},
    "others_like_you": {"en": "How others like you voted", "pt": "Como votaram pessoas como tu"},
    "everyone": {"en": "Everyone", "pt": "Todos"},
    "you_group": {"en": "{group}", "pt": "{group}"},
    "too_few": {"en": "Not enough players in your group yet to show their answers (we wait for 5).",
                "pt": "Ainda não há jogadores suficientes no teu grupo para mostrar as respostas (esperamos por 5)."},
    "first": {"en": "You are one of the first players: come back later to see how others voted.",
              "pt": "És dos primeiros a jogar: volta mais tarde para ver como votaram os outros."},
    "players": {"en": "{n} players", "pt": "{n} jogadores"},
    "your_record": {"en": "Your board record", "pt": "O teu registo no júri"},
    "what_happened": {"en": "What actually happened", "pt": "O que aconteceu de facto"},
    "share_title": {"en": "Put more people on the board", "pt": "Traz mais pessoas para o júri"},
    "share_text": {"en": "Would you let Tesla's camera-only “Full Self-Driving” on Portuguese roads? I sat on the Release Board (5 min, anonymous):",
                   "pt": "Deixavas o “Full Self-Driving” da Tesla, só com câmaras, circular nas estradas portuguesas? Fiz parte do Release Board (5 min, anónimo):"},
    "share_whatsapp": {"en": "Share on WhatsApp", "pt": "Partilhar no WhatsApp"},
    "copy_link": {"en": "Or copy the link:", "pt": "Ou copia a ligação:"},
    "method_note": {
        "en": "Results come from people who chose to play. They describe our participants, not Portuguese society.",
        "pt": "Os resultados vêm de quem escolheu jogar. Descrevem os nossos participantes, não a sociedade portuguesa.",
    },
    "facts_note": {
        "en": "Facts checked on {date}. Every source is linked on the cards and in our blog post.",
        "pt": "Factos verificados a {date}. Todas as fontes estão nos cartões e no nosso blogue.",
    },
}
