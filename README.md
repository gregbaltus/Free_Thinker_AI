# start the environement
conda activate freeThinkerIAv2

# install requirements
pip install -r requirements.txt

# new session (auto-creates Session1, Session2, ...)
python main.py

# new session (choosing the name)
python main.py --session MyNewSession

# If you want to add an description to your session 
python main.py --session MyNewSession --description "First free-thinking"

# If you want that the session be online on the backend
python main.py --session MyNewSession --description "First free-thinking" --sendServer

# resume an existing session
python main.py --session Session1

