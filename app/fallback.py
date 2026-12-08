from typing import Dict, List, Tuple

from app.models import AnswerItem, FinishInterviewResponse

TIMEOUT_MARKERS = {
    "[ответ не дан — время вышло]",
    "[no answer — time expired]",
    "[պատասխան չի տրվել — ժամանակը սպառվեց]",
}

QUESTION_BANK: Dict[Tuple[str, str, str], List[str]] = {
    # ==================== RUSSIAN ====================
    ("ru", "java", "intern"): [
        "В чём разница между примитивными и ссылочными типами в Java?",
        "Чем отличается оператор == от метода equals()?",
        "Назовите основные принципы ООП и приведите краткий пример каждого.",
        "Как работает конструкция try-catch-finally?",
        "Чем ArrayList отличается от обычного массива?",
    ],
    ("ru", "java", "junior"): [
        "В чём разница между ArrayList и LinkedList и когда что лучше выбрать?",
        "Как работает HashMap внутри и зачем нужен контракт hashCode() и equals()?",
        "Чем абстрактный класс отличается от интерфейса в Java?",
        "Что такое checked и unchecked исключения?",
        "Что означает ключевое слово final для класса, метода и переменной?",
    ],
    ("ru", "java", "middle"): [
        "Как устроен сборщик мусора (GC) в JVM и какие области памяти существуют?",
        "Сравните synchronized, volatile и ReentrantLock.",
        "Как работают Stream API и ленивые (lazy) операции в Java?",
        "Как избежать deadlock и утечек памяти в многопоточном Java-коде?",
        "Чем CompletableFuture отличается от ExecutorService?",
    ],
    ("ru", "java", "senior"): [
        "Объясните модель памяти Java (JMM) и отношение happens-before.",
        "Сравните G1, ZGC и Shenandoah под разные профили нагрузки.",
        "Как вы диагностируете утечки памяти и длительные паузы GC в production?",
        "Какие архитектурные компромиссы возникают в high-throughput Java-сервисах?",
        "Как виртуальные потоки (Project Loom) меняют подход к I/O-нагрузке?",
    ],
    ("ru", "python", "junior"): [
        "Что такое декораторы в Python и как они работают?",
        "Чем генератор (yield) отличается от обычной функции с return?",
        "Как работают *args и **kwargs?",
        "Какие типы в Python изменяемые (mutable), а какие неизменяемые (immutable)?",
        "Как устроено управление памятью и подсчёт ссылок в CPython?",
    ],
    ("ru", "kotlin", "junior"): [
        "В чём разница между scope-функциями let, run, with, apply и also?",
        "Что такое sealed class / sealed interface и где они применяются?",
        "Сравните object, companion object и обычный class.",
        "Как extension-функции устроены в байткоде JVM?",
        "Что такое suspend-функция и как устроены корутины на базовом уровне?",
    ],
    ("ru", "c++", "junior"): [
        "Что такое RAII и почему эта идиома критична для C++?",
        "Сравните умные указатели unique_ptr, shared_ptr и weak_ptr.",
        "Как работает полиморфизм и зачем нужен виртуальный деструктор?",
        "В чём разница между std::vector и std::list?",
        "Что такое undefined behavior (UB)? Приведите пару примеров.",
    ],
    ("ru", "javascript", "junior"): [
        "Что такое замыкание (closure) и зачем оно нужно на практике?",
        "Как определяется значение this в обычной и стрелочной функциях?",
        "Как работают Promise и async/await?",
        "Что такое всплытие (hoisting) переменных и функций?",
        "Как устроено прототипное наследование в JavaScript?",
    ],
    # ==================== ENGLISH ====================
    ("en", "java", "junior"): [
        "What is the difference between ArrayList and LinkedList, and when would you choose each?",
        "How does HashMap work internally and why is the hashCode() / equals() contract important?",
        "What is the difference between an abstract class and an interface in Java?",
        "What are checked vs unchecked exceptions?",
        "What does the final keyword do for classes, methods, and variables?",
    ],
    ("en", "python", "junior"): [
        "What are decorators in Python and how do they work?",
        "How does a generator (yield) differ from a regular function returning a list?",
        "How do *args and **kwargs work?",
        "Explain mutable vs immutable types in Python with examples.",
        "How do reference counting and memory management work in CPython?",
    ],
    ("en", "kotlin", "junior"): [
        "What is the difference between scope functions let, run, with, apply, and also?",
        "What are sealed classes / sealed interfaces and where are they useful?",
        "Compare object, companion object, and a regular class.",
        "How are extension functions compiled on the JVM?",
        "What is a suspend function and how do coroutines work at a basic level?",
    ],
    ("en", "c++", "junior"): [
        "What is RAII and why is it fundamental in C++?",
        "Compare unique_ptr, shared_ptr, and weak_ptr.",
        "How does polymorphism work and why do we need a virtual destructor?",
        "What is the difference between std::vector and std::list?",
        "What is undefined behavior (UB)? Give a couple of examples.",
    ],
    ("en", "javascript", "junior"): [
        "What is a closure and where is it used in practice?",
        "How is 'this' bound in regular functions vs arrow functions?",
        "How do Promises and async/await work?",
        "What is hoisting for variables and functions?",
        "How does prototypal inheritance work in JavaScript?",
    ],
    # ==================== ARMENIAN ====================
    ("hy", "java", "junior"): [
        "Ո՞րն է տարբերությունը ArrayList-ի և LinkedList-ի միջև, և ե՞րբ որն ընտրել:",
        "Ինչպե՞ս է կառուցված HashMap-ը ներսից և ինչո՞ւ է կարևոր hashCode() / equals() պայմանագիրը:",
        "Ինչո՞վ են տարբերվում աբստրակտ դասը և ինտերֆեյսը Java-ում:",
        "Որո՞նք են checked և unchecked բացառությունները:",
        "Ի՞նչ է անում final բառը դասի, մեթոդի և փոփոխականի համար:",
    ],
    ("hy", "python", "junior"): [
        "Ի՞նչ են դեկորատորները (decorators) Python-ում և ինչպե՞ս են աշխատում:",
        "Ո՞րն է տարբերությունը գեներատորի (yield) և սովորական return անող ֆունկցիայի միջև:",
        "Ինչպե՞ս են աշխատում *args-ը և **kwargs-ը:",
        "Բացատրեք փոփոխելի (mutable) և անփոփոխ (immutable) տիպերը օրինակներով:",
        "Ինչպե՞ս են կազմակերպված հիշողության կառավարումն ու հղումների հաշվարկը CPython-ում:",
    ],
    ("hy", "kotlin", "junior"): [
        "Ո՞րն է տարբերությունը let, run, with, apply և also ֆունկցիաների միջև:",
        "Ի՞նչ են sealed class / sealed interface-ները և որտե՞ղ են կիրառվում:",
        "Համեմատեք object, companion object և սովորական class-ը:",
        "Ինչպե՞ս են extension ֆունկցիաները կազմվում JVM բայթկոդում:",
        "Ի՞նչ է suspend ֆունկցիան և ինչպե՞ս են աշխատում կորուտինները:",
    ],
    ("hy", "c++", "junior"): [
        "Ի՞նչ է RAII-ն և ինչո՞ւ է այն կարևոր C++-ում:",
        "Համեմատեք unique_ptr, shared_ptr և weak_ptr խելացի ցուցիչները:",
        "Ինչպե՞ս է աշխատում պոլիմորֆիզմը և ինչո՞ւ է պետք վիրտուալ դեստրուկտոր:",
        "Ո՞րն է տարբերությունը std::vector-ի և std::list-ի միջև:",
        "Ի՞նչ է undefined behavior-ը (UB): Բերեք մի քանի օրինակ:",
    ],
    ("hy", "javascript", "junior"): [
        "Ի՞նչ է closure-ը (փակում) և որտե՞ղ է այն կիրառվում:",
        "Ինչպե՞ս է որոշվում this-ի արժեքը սովորական և arrow ֆունկցիաներում:",
        "Ինչպե՞ս են աշխատում Promise-ները և async/await-ը:",
        "Ի՞նչ է hoisting-ը փոփոխականների և ֆունկցիաների համար:",
        "Ինչպե՞ս է աշխատում պրոտոտիպային ժառանգումը JavaScript-ում:",
    ],
}

EVAL_TEXTS: Dict[str, Dict[str, str]] = {
    "ru": {
        "empty": "Ответы не были переданы.",
        "header": "Автоматический разбор собеседования ({language}, уровень {level}).",
        "note": "Примечание: оценка сформирована резервным модулем, так как ИИ-сервис временно недоступен.",
        "missed": "Ответ пропущен или не успел быть введён до окончания таймера.",
        "strong": "Хороший развёрнутый ответ; для максимума добавьте конкретный пример и граничные случаи.",
        "good": "Базовая мысль верна, но ответ стоит раскрыть глубже и подкрепить деталями.",
        "brief": "Очень краткий или оборванный из-за таймера ответ — тему рекомендуется проработать подробнее.",
        "comment_prefix": "   Комментарий: {verdict}",
        "summary": "Итог: отвечено {answered} из {total} вопросов.",
        "missed_list": "Пропущенные по таймеру вопросы: № {indices}.",
    },
    "en": {
        "empty": "No answers were submitted.",
        "header": "Automated interview review ({language}, {level} level).",
        "note": "Note: this evaluation was generated by the fallback module while the AI service is temporarily unavailable.",
        "missed": "No answer provided before the timer expired.",
        "strong": "Solid, detailed answer; adding edge cases and concrete examples would make it even stronger.",
        "good": "Good baseline explanation, though it would benefit from deeper technical details.",
        "brief": "Very brief or cut off by the timer — worth reviewing this topic more thoroughly.",
        "comment_prefix": "   Review: {verdict}",
        "summary": "Summary: {answered} of {total} questions answered.",
        "missed_list": "Timed-out questions: #{indices}.",
    },
    "hy": {
        "empty": "Պատասխաններ չեն ուղարկվել։",
        "header": "Հարցազրույցի ավտոմատ վերլուծություն ({language}, {level} մակարդակ):",
        "note": "Նշում՝ գնահատականը կազմվել է պահեստային մոդուլի կողմից, քանի որ ԱԲ ծառայությունը ժամանակավորապես անհասանելի է։",
        "missed": "Պատասխանը բաց է թողնվել կամ ժամանակը սպառվել է։",
        "strong": "Լավ և մանրամասն պատասխան. օրինակներն ու սահմանային դեպքերը կդարձնեն այն էլ ավելի ուժեղ։",
        "good": "Հիմնական միտքը ճիշտ է, սակայն արժե ավելի խորը բացել տեխնիկական մանրամասները։",
        "brief": "Շատ կարճ կամ ժամաչափի պատճառով կիսատ պատասխան. խորհուրդ է տրվում կրկնել թեման։",
        "comment_prefix": "   Մեկնաբանություն՝ {verdict}",
        "summary": "Ամփոփում՝ պատասխանված է {answered} / {total} հարց։",
        "missed_list": "Ժամանակի ավարտի պատճառով բաց թողնված հարցեր՝ № {indices}:",
    },
}


def is_missing_or_timeout(answer: str) -> bool:
    """Checks whether an answer is empty or contains a client timeout placeholder."""
    normalized = answer.strip().lower()
    return not normalized or normalized in TIMEOUT_MARKERS


def get_fallback_questions(
    language: str,
    level: str,
    ui_language: str = "ru",
) -> List[str]:
    """Returns 5 fallback questions tailored to language, level, and UI language."""
    lang = ui_language if ui_language in EVAL_TEXTS else "ru"
    prog = language.strip().lower()
    lvl = level.strip().lower()

    for candidate in ((lang, prog, lvl), (lang, prog, "junior")):
        if candidate in QUESTION_BANK:
            return list(QUESTION_BANK[candidate])

    if lang == "en":
        return [
            f"Explain the core principles of {language} at a {level} level.",
            f"How are errors and exceptions handled in {language}?",
            f"Which data structures do you use most often in {language} and why?",
            f"How do memory management and performance optimization work in {language}?",
            f"Describe a difficult bug or architectural challenge you solved in {language}.",
        ]
    if lang == "hy":
        return [
            f"Բացատրեք {language}-ի հիմնական սկզբունքները {level} մակարդակում:",
            f"Ինչպե՞ս են մշակվում սխալներն ու բացառությունները {language}-ում:",
            f"Տվյալների ո՞ր կառուցվածքներն եք ամենահաճախն օգտագործում {language}-ում և ինչու՞:",
            f"Ինչպե՞ս են կազմակերպվում հիշողության կառավարումն ու օպտիմալացումը {language}-ում:",
            f"Պատմեք բարդ խնդրի կամ սխալի մասին, որը լուծել եք {language}-ով:",
        ]
    return [
        f"Объясните ключевые особенности {language} на уровне {level}.",
        f"Как в {language} устроена обработка ошибок и исключений?",
        f"Какие структуры данных и коллекции вы чаще всего используете в {language}?",
        f"Как в {language} решаются задачи управления памятью и оптимизации?",
        f"Расскажите о сложной задаче или баге, который вы решили на {language}.",
    ]


def build_fallback_evaluation(
    language: str,
    level: str,
    answers: List[AnswerItem],
    ui_language: str = "ru",
) -> FinishInterviewResponse:
    """Produces a deterministic localized evaluation if the LLM service fails."""
    texts = EVAL_TEXTS.get(ui_language, EVAL_TEXTS["ru"])
    total = len(answers)
    if total == 0:
        return FinishInterviewResponse(score=0, feedback=texts["empty"])

    total_points = 0
    answered_count = 0
    missed_indices: List[int] = []
    lines: List[str] = [
        texts["header"].format(language=language, level=level),
        texts["note"],
        "",
    ]

    for idx, item in enumerate(answers, start=1):
        raw_answer = item.answer.strip()
        if is_missing_or_timeout(raw_answer):
            q_score = 0
            missed_indices.append(idx)
            verdict = texts["missed"]
        else:
            answered_count += 1
            length = len(raw_answer)
            if length >= 120:
                q_score = 88
                verdict = texts["strong"]
            elif length >= 45:
                q_score = 72
                verdict = texts["good"]
            else:
                q_score = 45
                verdict = texts["brief"]

        total_points += q_score
        lines.append(f"{idx}. {item.question}")
        lines.append(texts["comment_prefix"].format(verdict=verdict))
        lines.append("")

    score = max(0, min(100, round(total_points / total)))
    lines.append(texts["summary"].format(answered=answered_count, total=total))
    if missed_indices:
        missed_str = ", ".join(str(i) for i in missed_indices)
        lines.append(texts["missed_list"].format(indices=missed_str))

    return FinishInterviewResponse(score=score, feedback="\n".join(lines).strip())
