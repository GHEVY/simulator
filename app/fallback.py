from typing import Dict, List, Tuple

from app.models import AnswerItem, FinishInterviewResponse

TIMEOUT_MARKERS = {
    "[ответ не дан — время вышло]",
    "[no answer — time expired]",
    "[պատասխան չի տրվել — ժամանակը սպառվեց]",
}

QUESTION_BANK: Dict[Tuple[str, str], List[str]] = {
    ("java", "intern"): [
        "В чём разница между примитивными и ссылочными типами в Java?",
        "Чем отличается оператор == от метода equals()?",
        "Назовите основные принципы ООП и приведите краткий пример каждого.",
        "Как работает конструкция try-catch-finally?",
        "Чем ArrayList отличается от обычного массива?",
    ],
    ("java", "junior"): [
        "В чём разница между ArrayList и LinkedList и когда что лучше выбрать?",
        "Как работает HashMap внутри и зачем нужен контракт hashCode() и equals()?",
        "Чем абстрактный класс отличается от интерфейса в Java?",
        "Что такое checked и unchecked исключения?",
        "Что означает ключевое слово final для класса, метода и переменной?",
    ],
    ("java", "middle"): [
        "Как устроен сборщик мусора (GC) в JVM и какие области памяти существуют?",
        "Сравните synchronized, volatile и ReentrantLock.",
        "Как работают Stream API и ленивые (lazy) операции в Java?",
        "Как избежать deadlock и утечек памяти в многопоточном Java-коде?",
        "Чем CompletableFuture отличается от ExecutorService?",
    ],
    ("java", "senior"): [
        "Объясните модель памяти Java (JMM) и отношение happens-before.",
        "Сравните G1, ZGC и Shenandoah под разные профили нагрузки.",
        "Как вы диагностируете утечки памяти и длительные паузы GC в production?",
        "Какие архитектурные компромиссы возникают в high-throughput Java-сервисах?",
        "Как виртуальные потоки (Project Loom) меняют подход к I/O-нагрузке?",
    ],
    ("python", "intern"): [
        "Чем list отличается от tuple в Python?",
        "Как работают словари (dict) и множества (set)?",
        "Что такое list comprehension? Приведите пример.",
        "В чём разница между операторами is и ==?",
        "Зачем нужны виртуальные окружения (venv)?",
    ],
    ("python", "junior"): [
        "Что такое декораторы в Python и как они работают?",
        "Чем генератор (yield) отличается от обычной функции с return?",
        "Как работают *args и **kwargs?",
        "Какие типы в Python изменяемые (mutable), а какие неизменяемые (immutable)?",
        "Как устроено управление памятью и подсчёт ссылок в CPython?",
    ],
    ("python", "middle"): [
        "Что такое GIL и как он влияет на потоки и процессы в Python?",
        "Когда стоит использовать asyncio, а когда multiprocessing?",
        "Как работают контекстные менеджеры (__enter__ / __exit__) и contextlib?",
        "В чём разница между __new__ и __init__ и зачем нужны метаклассы?",
        "Как профилировать и устранять узкие места в Python-сервисе?",
    ],
    ("python", "senior"): [
        "Как устроен event loop в asyncio и чем опасны блокирующие вызовы?",
        "Как проектировать масштабируемые API на FastAPI/Django под высокую нагрузку?",
        "Как работают дескрипторы и протокол итераторов на уровне CPython?",
        "Какие стратегии кэширования, очередей задач и graceful shutdown вы применяете?",
        "Как обеспечивать строгую типизацию и качество кода в большом Python-проекте?",
    ],
    ("c++", "intern"): [
        "В чём разница между указателем (*) и ссылкой (&) в C++?",
        "Чем stack отличается от heap при выделении памяти?",
        "Что такое конструктор и деструктор класса?",
        "Зачем использовать модификатор const для переменных и методов?",
        "Как работают директивы #include и include guards?",
    ],
    ("c++", "junior"): [
        "Что такое RAII и почему эта идиома критична для C++?",
        "Сравните умные указатели unique_ptr, shared_ptr и weak_ptr.",
        "Как работает полиморфизм и зачем нужен виртуальный деструктор?",
        "В чём разница между std::vector и std::list?",
        "Что такое undefined behavior (UB)? Приведите пару примеров.",
    ],
    ("c++", "middle"): [
        "Объясните move-семантику, rvalue-ссылки (&&) и std::move.",
        "Что такое Rule of Three / Rule of Five / Rule of Zero?",
        "Как устроена таблица виртуальных методов (vtable)?",
        "Как работают шаблоны и SFINAE / concepts в современном C++?",
        "Какими инструментами вы ищете утечки памяти и гонки данных?",
    ],
    ("c++", "senior"): [
        "Объясните модель памяти C++11 и барьеры memory_order.",
        "Как оптимизировать кэш-локальность (data-oriented design) в low-latency системах?",
        "Какие риски несут ABI-совместимость и исключения на границах библиотек?",
        "Сравните корутины C++20 с асинхронными state machine.",
        "Как устроено lock-free программирование и что такое проблема ABA?",
    ],
    ("kotlin", "intern"): [
        "В чём разница между val и var в Kotlin?",
        "Как работает null-safety (?, ?., ?:, !!)?",
        "Что такое data class и какие методы он генерирует?",
        "Чем List отличается от MutableList?",
        "Чем выражение when удобнее классического switch?",
    ],
    ("kotlin", "junior"): [
        "В чём разница между scope-функциями let, run, with, apply и also?",
        "Что такое sealed class / sealed interface и где они применяются?",
        "Сравните object, companion object и обычный class.",
        "Как extension-функции устроены в байткоде JVM?",
        "Что такое suspend-функция и как устроены корутины на базовом уровне?",
    ],
    ("kotlin", "middle"): [
        "Как работают Dispatchers (Main, IO, Default) и structured concurrency?",
        "Сравните StateFlow, SharedFlow и LiveData.",
        "Зачем нужны модификаторы inline, noinline, crossinline и reified?",
        "Чем отличается обработка исключений в coroutineScope и supervisorScope?",
        "Как избежать утечек памяти при работе с корутинами в Android?",
    ],
    ("kotlin", "senior"): [
        "Как компилятор Kotlin преобразует suspend-функции в Continuation (CPS)?",
        "Как проектировать многомодульную Android / KMP архитектуру?",
        "Объясните cold Flow, backpressure и операторы flatMapLatest / conflate.",
        "Какие сложности возникают при шаринге состояния в Kotlin Multiplatform?",
        "Как ускорять сборку Gradle и оптимизировать рендеринг UI?",
    ],
    ("javascript", "intern"): [
        "В чём разница между var, let и const?",
        "Чем отличается == от === в JavaScript?",
        "Какие типы данных существуют в JavaScript?",
        "Чем метод массива map() отличается от forEach()?",
        "В чём разница между undefined и null?",
    ],
    ("javascript", "junior"): [
        "Что такое замыкание (closure) и зачем оно нужно на практике?",
        "Как определяется значение this в обычной и стрелочной функциях?",
        "Как работают Promise и async/await?",
        "Что такое всплытие (hoisting) переменных и функций?",
        "Как устроено прототипное наследование в JavaScript?",
    ],
    ("javascript", "middle"): [
        "Объясните работу Event Loop: Call Stack, Macrotasks и Microtasks.",
        "Как предотвратить race conditions и утечки памяти в SPA?",
        "В чём разница между debounce и throttle? Приведите примеры.",
        "Расскажите о безопасности CORS, cookies и JWT-аутентификации.",
        "Как оптимизировать рендеринг и размер бандла веб-приложения?",
    ],
    ("javascript", "senior"): [
        "Как движок V8 оптимизирует код (hidden classes, inline caching, GC)?",
        "Как проектировать микрофронтенды или высоконагруженные SSR/Node.js-сервисы?",
        "Какие стратегии кэширования, Web Workers и стриминга вы используете?",
        "Как выстроить надёжную наблюдаемость, error boundaries и тестирование?",
        "Как предотвращать рост памяти и блокировку Event Loop в Node.js?",
    ],
}


def is_missing_or_timeout(answer: str) -> bool:
    """Checks whether an answer is empty or contains a client timeout placeholder."""
    normalized = answer.strip().lower()
    return not normalized or normalized in TIMEOUT_MARKERS


def get_fallback_questions(language: str, level: str) -> List[str]:
    """Returns 5 fallback questions tailored to language and level."""
    key = (language.strip().lower(), level.strip().lower())
    if key in QUESTION_BANK:
        return list(QUESTION_BANK[key])

    junior_key = (language.strip().lower(), "junior")
    if junior_key in QUESTION_BANK:
        return list(QUESTION_BANK[junior_key])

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
) -> FinishInterviewResponse:
    """Produces a deterministic Russian evaluation if the LLM service fails."""
    total = len(answers)
    if total == 0:
        return FinishInterviewResponse(score=0, feedback="Ответы не были переданы.")

    total_points = 0
    answered_count = 0
    missed_indices: List[int] = []
    lines: List[str] = [
        f"Автоматический разбор собеседования ({language}, уровень {level}).",
        "Примечание: оценка сформирована резервным модулем, так как ИИ-сервис временно недоступен.",
        "",
    ]

    for idx, item in enumerate(answers, start=1):
        raw_answer = item.answer.strip()
        if is_missing_or_timeout(raw_answer):
            q_score = 0
            missed_indices.append(idx)
            verdict = "Ответ пропущен или не успел быть введён до окончания таймера."
        else:
            answered_count += 1
            length = len(raw_answer)
            if length >= 120:
                q_score = 88
                verdict = "Хороший развёрнутый ответ; для максимума добавьте конкретный пример и граничные случаи."
            elif length >= 45:
                q_score = 72
                verdict = "Базовая мысль верна, но ответ стоит раскрыть глубже и подкрепить деталями."
            else:
                q_score = 45
                verdict = "Очень краткий или оборванный из-за таймера ответ — тему рекомендуется проработать подробнее."

        total_points += q_score
        lines.append(f"{idx}. {item.question}")
        lines.append(f"   Комментарий: {verdict}")
        lines.append("")

    score = max(0, min(100, round(total_points / total)))
    lines.append(f"Итог: отвечено {answered_count} из {total} вопросов.")
    if missed_indices:
        missed_str = ", ".join(str(i) for i in missed_indices)
        lines.append(f"Пропущенные по таймеру вопросы: № {missed_str}.")

    return FinishInterviewResponse(score=score, feedback="\n".join(lines).strip())
