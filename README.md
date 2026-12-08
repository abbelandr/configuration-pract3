# Учебная виртуальная машина — вариант 2

Проект содержит ассемблер и интерпретатор учебной виртуальной машины
(УВМ) по спецификации практической работы № 3, вариант 2.

## Структура

- `src/uvm/` — исходный код ассемблера, кодека и интерпретатора.
- `tests/` — автоматические тесты.
- `examples/` — программы на CSV-языке ассемблера.
- `run.sh`, `run.bat` — примеры команд запуска.

## Язык ассемблера

Каждая строка CSV задаёт одну команду. Разделитель — запятая.
Пробелы вокруг полей игнорируются. Пустые строки и строки,
начинающиеся с `#`, пропускаются.

Формат команд:

- `LOAD,address,value` — записать константу в память.
- `READ,base_address,offset,destination` — прочитать значение
  по адресу `memory[memory[base_address] + offset]`.
- `WRITE,source_address,pointer_address` — записать значение
  `memory[source_address]` по адресу `memory[pointer_address]`.
- `SHR,offset,pointer_address,second_address,result_pointer_address`
  — выполнить логический сдвиг вправо и записать результат
  по адресу `memory[result_pointer_address]`.

Числа задаются в десятичной системе счисления.

## Установка и запуск

Требуется Python 3.10 или новее. Внешние зависимости не нужны.

Сборка не требуется. Из корня репозитория:

```bash
python -m unittest discover -s tests -v
PYTHONPATH=src python -m uvm.assembler examples/specification.csv program.bin --test
PYTHONPATH=src python -m uvm.interpreter program.bin memory.xml 0 120
```

В Windows можно использовать `run.bat`; в Linux/macOS — `bash run.sh`.

## Проверка

Тесты проверяют поля и байты команд из методички, работу памяти,
логический сдвиг и задачу с двумя векторами длиной 10.

## Интерпретатор и дамп памяти

После сборки бинарного файла его можно выполнить командой:

```bash
PYTHONPATH=src python -m uvm.interpreter program.bin memory.xml 0 120
```

Последние два аргумента — начальный и конечный адреса дампа
(оба включаются). Память команд и данных представлена общим
адресным пространством. Дамп сохраняется в XML.

## Арифметико-логическое устройство

Команда `SHR,offset,pointer,second,result_pointer` вычисляет первый
операнд из `memory[memory[pointer] + offset]`, сдвигает его вправо
на число бит, заданное `memory[second]`, и записывает результат
в `memory[memory[result_pointer]]`. Для логического сдвига значения
операндов должны быть неотрицательными.

## Этап 5: обработка векторов

В `examples/vector_case1.csv`, `vector_case2.csv` и
`vector_case3.csv` находятся три программы с разными входными данными.
В каждой программе первый вектор содержит 10 исходных значений,
второй — 10 величин сдвига. Результат записывается поверх второго
вектора (адреса 2000–2009), как требует формулировка задания.

Пример запуска первого варианта:

```bash
PYTHONPATH=src python -m uvm.assembler examples/vector_case1.csv case1.bin
PYTHONPATH=src python -m uvm.interpreter case1.bin case1.xml 2000 2009
```

Для остальных примеров замените `vector_case1.csv` на `vector_case2.csv`
или `vector_case3.csv`, а имена выходных файлов — на `case2` и `case3`.


Дополнительная программа `examples/memory_copy.csv` демонстрирует
копирование массива из трех элементов между областями памяти.
