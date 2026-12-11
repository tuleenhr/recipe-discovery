> **About this copy.** Recipify was built by Team Umber-4, five students at King's College London, as a software engineering group project in 2025. This is a clean copy of the team's private repository: the final code in one commit, without the commit history. It's published as a portfolio copy by Tuleen Rowaihy, one of the team members listed below. The only code change is that the Django secret key is read from the `DJANGO_SECRET_KEY` environment variable.

# Team Umber-4 Small Group project

## Team members
The members of the team are:
- Abdullah Alsabah
- Navid Khojasteh Abbasi
- Nabila Maulavi
- Sara Mukarram Naim
- Tuleen Rowaihy

## Project structure
The project is called `recipify`.  It currently consists of a single app `recipes`.

## Deployed version of the application
The deployed version of the application can be found at https://nabinabi8.pythonanywhere.com.

## Installation instructions
To install the software and use it in your local development environment, you must first set up and activate a local development environment.  The project source code has been developed using Python 3.12, so you are recommended to use the same version.  From the root of the project:

```
$ python3.12 -m venv venv
$ source venv/bin/activate
```

If your system does not have `python3.12` installed and you are unable to install Python 3.12 as a version you can explicitly refer to from the CLI, then replace `python3.12` by `python3` or `python`, provide this employs a relatively recent version of Python.

Install all required packages:

```
$ pip3 install -r requirements.txt
```

Migrate the database:

```
$ python3 manage.py migrate
```

Seed the development database with:

```
$ python3 manage.py seed
```

Run all tests with:
```
$ python3 manage.py test
```

*The above instructions should work in your version of the application.  If there are deviations, declare those here in bold.  Otherwise, remove this line.*

## Sources
The packages used by this application are specified in `requirements.txt`

*Declare are other sources here, and remove this line*
