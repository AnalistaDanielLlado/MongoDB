# Domotic Log Processing
### Procesamiento de datos IoT con Python y MongoDB

# 🇪🇸 Español

## Descripción del proyecto

Proyecto desarrollado en Python que simula un sistema de monitorización domótica mediante dispositivos IoT. Genera registros de sensores, procesa los archivos recibidos, valida las mediciones, normaliza los datos y almacena los registros válidos en MongoDB.

El proyecto implementa un pipeline de ingesta y procesamiento de datos utilizando archivos JSON como almacenamiento intermedio entre la generación y el procesamiento de los registros.

## Arquitectura

El sistema está organizado en dos componentes principales:

- **Producer:** simula dispositivos IoT, como termostatos y sensores de calidad del aire. Genera mediciones y las almacena en archivos JSON.
- **Processor:** recoge los archivos pendientes, valida los datos, normaliza su estructura y almacena los registros válidos en MongoDB. Los registros no válidos se trasladan a una carpeta independiente.

Además, cuenta con un módulo de conexión a MongoDB y un archivo principal para la ejecución del proyecto.

## Flujo de procesamiento

1. Generación de datos simulados de dispositivos IoT.
2. Creación y almacenamiento de registros en archivos JSON.
3. Detección y validación de los tipos de dispositivos.
4. Validación de las mediciones y sus rangos permitidos.
5. Normalización de los registros según el tipo de dispositivo.
6. Inserción de documentos válidos en MongoDB.
7. Traslado de registros no válidos a `logs/not_valid/`.
8. Eliminación de los archivos procesados correctamente.

## Tecnologías utilizadas

- **Python:** desarrollo de los módulos de generación y procesamiento.
- **MongoDB:** almacenamiento de los registros procesados.
- **PyMongo:** conexión e interacción con MongoDB.
- **MongoDB Compass:** visualización y consulta de documentos.
- **JSON:** formato de intercambio y almacenamiento intermedio.
- **FileLock:** control de acceso concurrente a los archivos.

## Estructura de los datos

Los registros de los distintos dispositivos se normalizan utilizando una estructura común.

**Termostato:**

```json
{
  "device_type": "THERMOSTAT",
  "measurements": {
    "temperature": 24.1,
    "humidity": 63.4
  }
}
```

**Sensor de calidad del aire:**

```json
{
  "device_type": "AIR_QUALITY",
  "measurements": {
    "co2_level": 683.2,
    "particle_level": 15
  }
}
```

MongoDB genera automáticamente el campo `_id` para identificar cada documento.

## Estructura del proyecto

```text
DomoticLogProcessing/
│
├── logs/
│   ├── not_valid/
│   └── *.json
│
├── processors/
│   ├── logs/
│   └── domotic_log_processor.py
│
├── producers/
│   ├── logs/
│   └── domotic_log_producer.py
│
├── DBConnection.py
├── main.py
└── README.md
```

## Funcionalidades principales

- Simulación de dispositivos IoT.
- Generación automática de registros de sensores.
- Validación de datos y detección de valores fuera de los rangos permitidos.
- Normalización de estructuras de datos.
- Procesamiento automatizado de archivos JSON.
- Bloqueo de archivos mediante FileLock.
- Almacenamiento de documentos en MongoDB.
- Gestión y separación de registros no válidos.

## Objetivos de aprendizaje

Este proyecto permite trabajar con conceptos fundamentales de Data Engineering:

- Ingesta y procesamiento de datos.
- Validación y calidad de datos.
- Transformación y normalización.
- Bases de datos NoSQL orientadas a documentos.
- Gestión de archivos y procesamiento concurrente.
- Automatización de pipelines de datos.

---

# 🇬🇧 English

# Domotic Log Processing
### IoT Data Processing with Python and MongoDB

## Project Overview

A Python-based project that simulates a smart home monitoring system using IoT devices. It generates sensor logs, processes incoming files, validates measurements, normalizes data structures, and stores valid records in MongoDB.

The project implements a data ingestion and processing pipeline using JSON files as an intermediate storage layer between data generation and processing.

## Architecture

The system is organized into two main components:

- **Producer:** simulates IoT devices, such as thermostats and air quality sensors. It generates sensor readings and stores them in JSON files.
- **Processor:** collects pending files, validates incoming data, normalizes their structure, and stores valid records in MongoDB. Invalid records are moved to a separate directory.

The project also includes a MongoDB connection module and a main entry point for running the application.

## Processing Workflow

1. Generate simulated IoT sensor readings.
2. Create and store logs as JSON files.
3. Identify and validate device types.
4. Validate measurements and their accepted ranges.
5. Normalize records according to the device type.
6. Insert valid documents into MongoDB.
7. Move invalid records to `logs/not_valid/`.
8. Delete successfully processed files.

## Technologies

- **Python:** development of the data generation and processing modules.
- **MongoDB:** storage of processed records.
- **PyMongo:** MongoDB connectivity and interaction.
- **MongoDB Compass:** document visualization and querying.
- **JSON:** data exchange and intermediate storage format.
- **FileLock:** concurrent file access control.

## Data Structure

Records from different device types are normalized into a common structure.

**Thermostat:**

```json
{
  "device_type": "THERMOSTAT",
  "measurements": {
    "temperature": 24.1,
    "humidity": 63.4
  }
}
```

**Air Quality Sensor:**

```json
{
  "device_type": "AIR_QUALITY",
  "measurements": {
    "co2_level": 683.2,
    "particle_level": 15
  }
}
```

MongoDB automatically generates the `_id` field to identify each document.

## Project Structure

```text
DomoticLogProcessing/
│
├── logs/
│   ├── not_valid/
│   └── *.json
│
├── processors/
│   ├── logs/
│   └── domotic_log_processor.py
│
├── producers/
│   ├── logs/
│   └── domotic_log_producer.py
│
├── DBConnection.py
├── main.py
└── README.md
```

## Key Features

- IoT device simulation.
- Automatic sensor log generation.
- Data validation and detection of values outside accepted ranges.
- Data structure normalization.
- Automated JSON file processing.
- File locking using FileLock.
- MongoDB document storage.
- Invalid record handling and separation.

## Learning Objectives

This project explores fundamental Data Engineering concepts:

- Data ingestion and processing.
- Data validation and quality control.
- Data transformation and normalization.
- NoSQL document-oriented databases.
- File management and concurrent processing.
- Data pipeline automation.

---

**Project:** Domotic Log Processing  
**Language:** Python  
**Database:** MongoDB
