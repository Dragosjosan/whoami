# Who are you

- Inspired by the linux terminal command `whoami`, this application maps a name (first last, first or last) to a country, sex and distribution after year popularity

# Users and intended audience

Users who want to:
- avoid mistakes in Emails by switching the last with first name
- know more about person they are comunicating with
- are curious about a name's origin

# Product requirement

- It takes a name (any combination of first and last) and outputs probabilitties of it's origin, sex, and age.
- It doesn't allow more than a two-fold composed first name (e.g. Marc-Anthony Smith, Marc Anthony Smith, etc.)
- If it's not a real name, it rejects it.
- I shows the name on a virtal abstracted globe

# Technical implementation

- Fronted in React Typescript 
- FastAPI Backend 
- SQLite database. Make sure you take into consideration that the app works in a container, and we need a stable mount not ephemeral.
- JEV or google decisions models are used (need to be swapable) as prediction engine. They need to be swapable

# Design

- A combination between mock 1 and mock 3 from @mocks/
- It should follow the design principle KISS (keep it simple stupid) like in Steve Krug's "Don't make me think"
- The design system from @josanai-design is followed

# Deployment

- On linux VPS using Nginx and Dockercompose

# User flow

- The user enters a name > a validation takes place 
- JEV or Google decision model is called
- Result is displayed

## Validation

- Has at most 3 words (first, last, first composed)
- Rejects any special characters (e.g. $, %,^, etc)
- Alows names with accent (e.g. french, etc) so not only UTF-8

# Marketing

- A logo "WhoAmI?" is needed, similar to the Level8 (one)
- We need an animation for the marketing stunt. Similar to the meme where one has to push the red button with two bad choices, and we help.

# AI Instructions

## Work Process
- We follow a step by step approach, where I can exercise Dilligence (check logic, implementation, design, etc)

## Code implementation

- Python code with types (pydantic) and checks through ruff, ty
- No comments are used when generating code
- All function names are easy to understand, as made for lay people

## Project structure

- A Makefile is created to run commands such as docker build, etc
- Modular code, modules/files are small and are categorized per functionality.
- Is open source, so it needs to look professional. Not complicated, but professional
- README build just like this plan.
- A draw.io diagram is available for the architecture (even though it's simple)

## Repo design 

- It should look professional
- Each decision you make here, needs to be in this direction: easy to understand and professional

## AI pushback

- Always push back if you think my instruction doesn't move us towards our goal: solve the user problem of not knowing enough about the name and showcasing my AI skills
