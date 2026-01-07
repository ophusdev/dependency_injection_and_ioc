#!/usr/bin/env python

import csv
import json
from abc import ABC, abstractmethod
from collections.abc import Callable
from pathlib import Path
from typing import Any

from pydantic import BaseModel


class DataItem(BaseModel):
    id: int
    name: str
    continent: str


### interface
class Reader(ABC):
    @abstractmethod
    def read(self) -> list[DataItem]: ...


class Transformer(ABC):
    @abstractmethod
    def apply(self, data: list[DataItem]) -> list[DataItem]: ...


class Exporter(ABC):
    @abstractmethod
    def export(self, data: list[DataItem]) -> None: ...


## implementation
class CsvReader(Reader):
    def __init__(self, path: str) -> None:
        self.path = path

    def read(self) -> list[DataItem]:
        with Path.open(self.path, encoding="utf-8") as file:
            reader = csv.reader(file, delimiter=";")

            next(reader, None)  # skip header

            return [DataItem(id=int(r[0]), name=r[1], continent=r[2]) for r in reader]


class MemoryReader(Reader):
    def read(self) -> list[DataItem]:
        return [
            DataItem(id=1, name="New York", continent="America"),
            DataItem(id=2, name="Rome", continent="Europe"),
        ]


class EuropeTransformer(Transformer):
    @property
    def get_continent_tag(self) -> str:
        return "Europe"

    def apply(self, data: list[DataItem]) -> list[DataItem]:
        return [d for d in data if d.continent == self.get_continent_tag]


class AmericaTransformer(Transformer):
    @property
    def get_continent_tag(self) -> str:
        return "America"

    def apply(self, data: list[DataItem]) -> list[DataItem]:
        return [d for d in data if d.continent == self.get_continent_tag]


class JsonExporter(Exporter):
    def __init__(self, path: str) -> None:
        self.path = path

    def export(self, data: list[DataItem]) -> None:
        with Path.open(self.path, "w", encoding="utf-8") as f:
            plain_items = [d.model_dump(mode="json") for d in data]

            json.dump(plain_items, f, indent=4)


## class
class WorldCity:
    def __init__(self, reader: Reader, transformer: Transformer, exporter: Exporter) -> None:
        self.reader = reader
        self.transformer = transformer
        self.exporter = exporter

    def run(self) -> None:
        data = self.reader.read()
        cleaned = self.transformer.apply(data)
        self.exporter.export(cleaned)


class ProviderNotFoundError(Exception):
    def __init__(self, name: str) -> None:
        super().__init__(f'provider "{name}" not found')


class Container:
    def __init__(self) -> None:
        self.providers = {}

    def register(self, name: str, provider: Callable[[], Any]) -> None:
        self.providers[name] = provider

    def resolve(self, name: str) -> Any:  # noqa: ANN401
        if name not in self.providers:
            raise ProviderNotFoundError(name)

        return self.providers[name]()


if __name__ == '__main__':
    csv_reader = CsvReader("_samples/data.csv")
    memory_reader = MemoryReader()

    eu_transformer = EuropeTransformer()
    america_transformer = AmericaTransformer()
    json_exporter = JsonExporter("output/3_export.json")

    container = Container()
    container.register("reader", lambda: csv_reader)
    container.register("transformer", lambda: america_transformer)
    container.register("exporter", lambda: json_exporter)

    world_city = WorldCity(
        reader=container.resolve("reader"),
        transformer=container.resolve("transformer"),
        exporter=container.resolve("exporter"),
    )

    container.register("pipeline", lambda: world_city)

    pipeline: WorldCity = container.resolve("pipeline")
    pipeline.run()
