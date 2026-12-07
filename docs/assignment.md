---
title: Clustering and Applications — Assignment Summary
short_title: Clustering assignment
label: dm-project-clustering-paper
description: English checklist of the official clustering-paper reproduction assignment.
---

# Clustering and Applications — Assignment Summary

This checklist summarizes the [official assignment](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/clustering-paper/). It is a convenience for the project team; the instructor-maintained page is authoritative.

## Project objective

Each group selects an assigned clustering paper, explains it in its own words, implements the proposed method from the paper, reproduces some of its experiments, evaluates deviations, and reports conclusions supported by evidence. Public author code may be used for comparison, but the group must implement the method independently.

## Paper analysis

The report should cover:

- The problem, motivation, and practical context.
- At least two prior methods discussed by the paper, their core ideas, and their limitations.
- The paper's theoretical, technical, and empirical contributions in the group's own words.
- Notation, formal problem statement, pipeline, and mathematical explanation of each major component.
- Relevant theoretical properties and time/space complexity.
- Critical analysis with at least three evidence-backed strengths, two limitations, implicit assumptions, and at least two future directions.

## Experimental reproduction

- Use Python 3.9 or newer. Implement the central clustering algorithm independently; do not copy or directly modify the authors' implementation.
- Reproduce either the full main experiment set or at least two core experiments, including a main result table or figure. Compare the group's values with the paper and explain deviations.
- Include a team-designed ablation and an evaluation on at least one dataset absent from the paper.
- Report at least three appropriate clustering metrics. For labeled data the assignment lists ACC with Hungarian matching, NMI, and ARI; it also suggests silhouette, Davies–Bouldin, and Calinski–Harabasz for unlabeled data.
- Fix random seeds where appropriate. Important functions need docstrings describing purpose, parameters, and return values.
- Explain added preprocessing dependencies and obtain instructor approval where the assignment requires it.

The original assignment names Marimo notebooks and Molab publication. The teaching assistant explicitly approved Google Colab for this group because the new Molab account was waitlisted. This repository therefore links the four native Colab notebooks in its README and notebook index.

## Report requirements

- Submit `Report.pdf` at the repository root using IEEE conference format.
- Main content must be 10–15 pages, excluding references and appendices.
- Include an approximately half-page abstract, introduction, method, critical analysis, experiment description/results, and conclusion.
- Include the original paper and at least five relevant references.
- Give every figure and table a caption and cite it in the text. Number equations and explain every symbol. Do not copy figures from the original paper.
- The assignment permits Vietnamese or English for the report and requires one language consistently. The team has chosen English for the repository and report.

## Repository and publication checklist

- Maintain one public GitHub repository for source code, notebooks, the original paper PDF, report PDF, and run instructions.
- The README must identify members and student IDs, list each member's task division, give setup/run instructions, map each experiment notebook to its public notebook link and W&B run, and link the shared W&B project.
- Include the original paper PDF under `paper/`.
- Document dataset names, versions, and sources. If a dataset copy is used, record its SHA-256 checksum; host oversized data outside Git and link it from the README.
- Track all experiments in one public W&B project with run configuration, seed, metrics, and run names that can be matched to report values.

## Grading summary

| Component | Weight |
| --- | ---: |
| Paper analysis: context, method, and critique | 45% |
| Experimental reproduction and analysis | 50% |
| Evidence quality, report presentation, and source quality | 5% |

Academic integrity is essential. The group must be able to explain its implementation and report during the oral defense. See the [official assignment](https://hcmus-cs-ta.github.io/lab-book/data-mining/projects/clustering-paper/) for the full rubric, deadlines, and instructor updates.
