
from flask import Flask, render_template, request, jsonify, g, redirect, url_for
import sqlite3
import random
import time
import os
from datetime import datetime

app = Flask(__name__)
app.config['DATABASE'] = os.path.join(app.root_path, 'quiz.db')
app.config['SECRET_KEY'] = 'replace-this-with-a-secure-key'

# ---------- Question bank (50 MCQs) ----------
QUESTIONS = [
{'answer': 'int',
 'options': ['int', 'void', 'float', 'char'],
 'question': 'What is the default return type of main() in C if not specified?'},
{'answer': 'stdio.h',
 'options': ['stdlib.h', 'stdio.h', 'conio.h', 'string.h'],
 'question': 'Which header file is required for printf()?'},
{'answer': '*',
 'options': ['#', '&', '*', '%'],
 'question': 'Which symbol is used to denote a pointer in C?'},
{'answer': '2',
 'options': ['2.5', '2', '3', 'Error'],
 'question': 'What will be the output of printf("%d", 5/2); ?'},
{'answer': '#define',
 'options': ['fixed', 'constant', '#define', 'immutable'],
 'question': 'Which keyword is used to create symbolic constants?'},
{'answer': 'Both // and /* */',
 'options': ['// comment', '/* comment */', '# comment', 'Both // and /* */'],
 'question': 'Which of the following is a correct comment in C?'},
{'answer': 'malloc',
 'options': ['malloc', 'new', 'alloc', 'create'],
 'question': 'Which function is used to allocate dynamic memory in C?'},
{'answer': '&&',
 'options': ['&', '&&', 'and', '||'],
 'question': 'Which operator is used for logical AND in C?'},
{'answer': 'Length of string excluding null terminator',
 'options': ['Number of bytes allocated',
             'Length of string excluding null terminator',
             'Length including null terminator',
             'Capacity'],
 'question': 'What does the strlen() function return?'},
{'answer': 'return',
 'options': ['exit', 'return', 'break', 'stop'],
 'question': 'Which of these is used to exit from a function?'},
{'answer': '1 byte',
 'options': ['1 byte', '2 bytes', '4 bytes', 'Depends on compiler'],
 'question': 'What is the size of char on most systems?'},
{'answer': 'stdlib.h',
 'options': ['stdio.h', 'stdlib.h', 'string.h', 'memory.h'],
 'question': 'Which header file contains malloc and free?'},
{'answer': 'do-while',
 'options': ['for', 'while', 'do-while', 'none'],
 'question': 'Which loop is guaranteed to execute its body at least once?'},
{'answer': '2var',
 'options': ['_var', '2var', 'var2', 'var_2'],
 'question': 'Which of the following is NOT a valid variable name in C?'},
{'answer': '6',
 'options': ['5', '6', 'Undefined', 'Error'],
 'question': 'What is the output of: int a=5; printf("%d", ++a); ?'},
{'answer': 'volatile',
 'options': ['auto', 'extern', 'volatile', 'static'],
 'question': 'Which of the following is not a storage class in C?'},
{'answer': 'Undefined/implementation-defined',
 'options': ['10 11', '11 11', 'Undefined/implementation-defined', '10 10'],
 'question': 'What is the output of: int x=10; printf("%d %d", x, ++x); ?'},
{'answer': 'size_t',
 'options': ['int', 'size_t', 'long', 'void'],
 'question': 'The sizeof operator returns a result of which type?'},
{'answer': 'string.h',
 'options': ['string.h', 'strings.h', 'memory.h', 'stddef.h'],
 'question': 'Which header is required for memset function?'},
{'answer': '3',
 'options': ['3', '4', 'Undefined', 'Error'],
 'question': 'What will be the output? int a=3; printf("%d", a++);'},
{'answer': 'strcmp',
 'options': ['strcmp', 'strcomp', 'streq', 'compare'],
 'question': 'Which function compares two strings?'},
{'answer': 'continue',
 'options': ['break', 'continue', 'skip', 'pass'],
 'question': 'Which statement is used to skip current iteration of loop?'},
{'answer': '%q',
 'options': ['%d', '%f', '%s', '%q'],
 'question': 'Which of these is not a valid format specifier?'},
{'answer': 'stddef.h',
 'options': ['stddef.h', 'stdio.h', 'stdlib.h', 'math.h'],
 'question': 'Which header contains the definition of NULL?'},
{'answer': 'External linkage/defined elsewhere',
 'options': ['Local variable',
             'External linkage/defined elsewhere',
             'Static variable',
             'Constant'],
 'question': "What does the 'extern' keyword indicate?"},
{'answer': 'scanf',
 'options': ['scanf', 'fgets', 'gets', 'read'],
 'question': 'Which function can read formatted input from stdin?'},
{'answer': '2',
 'options': ['0', '2', '1', '3'],
 'question': 'What is the result of bitwise AND between 6 (110) and 3 (011)?'},
{'answer': '*',
 'options': ['*', '+', 'Same', 'Depends'],
 'question': 'Which operator has higher precedence: * or + ?'},
{'answer': 'union',
 'options': ['array', 'union', 'struct', 'pointer'],
 'question': 'Which of the following can store multiple data types in C?'},
{'answer': 'math.h',
 'options': ['math.h', 'cmath', 'stdlib.h', 'stdio.h'],
 'question': 'Which header is used for mathematical functions like sqrt?'},
{'answer': 'Define alias for type',
 'options': ['Create new variable',
             'Define alias for type',
             'Allocate memory',
             'Typecast'],
 'question': "What is the purpose of 'typedef'?"},
{'answer': 'int *p;',
 'options': ['int *p;', 'int p*;', '*int p;', 'pointer int p;'],
 'question': 'Which is correct way to declare a pointer to int?'},
{'answer': 'Make variable read-only',
 'options': ['Make variable read-only',
             'Make variable global',
             'Allocate on heap',
             'Optimize variable'],
 'question': "What does 'const' qualifier do?"},
{'answer': 'H',
 'options': ['H', 'e', 'Hello', 'Error'],
 'question': 'What is the output of: char str[] = "Hello"; printf("%c", '
             '*&*str); ?'},
{'answer': 'Freeing memory and still using pointer',
 'options': ['Not allocating memory',
             'Freeing memory and still using pointer',
             'Using malloc',
             'Declaring pointer'],
 'question': 'Which situation causes a dangling pointer?'},
{'answer': 'Members occupy separate memory',
 'options': ['Members share same memory',
             'Members occupy separate memory',
             'Structs cannot contain pointers',
             'Structs cannot be nested'],
 'question': 'Which statement about struct in C is true?'},
{'answer': 'Dynamic dispatch/callbacks',
 'options': ['Recursion',
             'Dynamic dispatch/callbacks',
             'Inline expansion',
             'Compile time optimization'],
 'question': 'What are function pointers primarily used for?'},
{'answer': 'Nested functions (functions inside functions)',
 'options': ['Recursion',
             'Function pointers',
             'Nested functions (functions inside functions)',
             'Global variables'],
 'question': 'Which of these is NOT allowed in standard C?'},
{'answer': 'Behavior not specified by standard',
 'options': ['Well-defined compile behavior',
             'Behavior not specified by standard',
             'Optimized behavior',
             'Runtime error always'],
 'question': 'What is undefined behavior?'},
{'answer': 'Using tools like Valgrind and freeing allocated memory',
 'options': ['Not freeing memory',
             'Freeing memory when not needed',
             'Using tools like Valgrind and freeing allocated memory',
             'Using global variables only'],
 'question': 'Which technique helps avoid memory leaks?'},
{'answer': 'string.h',
 'options': ['string.h', 'strings.h', 'stdio.h', 'stdlib.h'],
 'question': 'Which header provides strtok?'},
{'answer': 'Undefined behavior (may crash)',
 'options': ['Compiler error',
             'Undefined behavior (may crash)',
             'Automatically resized',
             'Wraps around safely'],
 'question': 'What happens when you access array out of bounds?'},
{'answer': 'Array name is a constant pointer to first element',
 'options': ['Array name is a constant pointer to first element',
             'Array is a pointer variable you can reassign',
             'Pointer cannot point to array',
             'Array elements are non-contiguous'],
 'question': 'Which of the following is true about pointers and arrays?'},
{'answer': 'memcpy returns pointer to destination',
 'options': ['memcpy returns void*',
             'memcpy returns pointer to destination',
             'memcpy returns int',
             'memcpy returns size_t'],
 'question': 'Which function returns the number of bytes copied by memcpy?'},
{'answer': 'Implementation-defined (arithmetic in many)',
 'options': ['Always logical shift',
             'Implementation-defined (arithmetic in many)',
             'Undefined',
             'Compiler error'],
 'question': 'What is the result of right shift of signed negative integer is '
             'implementation-defined or arithmetic?'},
{'answer': 'fgets()',
 'options': ['gets()', 'scanf("%s")', 'fgets()', 'gets_s()'],
 'question': 'Which is correct for reading a full line including spaces '
             'safely?'},
{'answer': 'assignment (=)',
 'options': ['memcpy', 'manual field copy', 'assignment (=)', 'malloc'],
 'question': 'Which of these is fastest way to copy small fixed-size POD '
             'structs?'},
{'answer': 'Missing semicolon after function',
 'options': ['Missing semicolon after function',
             'Extra semicolon',
             'Using sizeof on type',
             'Declaring prototype'],
 'question': 'Which of the following will cause compile-time error?'},
{'answer': 'Undefined/indeterminate',
 'options': ['Zero', 'Undefined/indeterminate', 'Null', 'Depends on compiler'],
 'question': 'What is the value of an uninitialized local automatic variable?'},
{'answer': 'fgets',
 'options': ['gets_s', 'fgets', 'scanf', 'readline'],
 'question': 'Which function is safer replacement for gets()?'}
]

# ---------- Database helpers ----------
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(app.config['DATABASE'])
        db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    cur = db.cursor()
    cur.execute(\"\"\"CREATE TABLE IF NOT EXISTS leaderboard) (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    time_taken REAL NOT NULL,
                    played_at TEXT NOT NULL
                )\"\"\")
    db.commit()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# ---------- Routes ----------
@app.before_first_request
def setup():
    init_db()

@app.route('/')
def index():
    # we send number of questions available to the client
    return render_template('index.html', total=len(QUESTIONS))

@app.route('/start', methods=['POST'])
def start():
    data = request.get_json() or {}
    # shuffle and select up to requested count
    count = int(data.get('count', 10))
    count = min(max(1, count), len(QUESTIONS))
    q_indices = random.sample(range(len(QUESTIONS)), count)
    # prepare questions without revealing answers
    questions = []
    for idx in q_indices:
        q = QUESTIONS[idx].copy()
        answers = q.pop('options')
        # shuffle options but keep track of correct index mapping by value
        shuffled = answers.copy()
        random.shuffle(shuffled)
        questions.append({
            'id': idx,
            'question': q['question'],
            'options': shuffled
        })
    # record start time on client; server just returns questions
    return jsonify({'questions': questions, 'count': count})

@app.route('/submit', methods=['POST'])
def submit():
    data = request.get_json() or {}
    name = data.get('name', 'Anonymous')[:50]
    answers = data.get('answers', [])  # list of {id, answer}
    time_taken = float(data.get('time_taken', 0.0))
    score = 0
    for a in answers:
        qid = int(a.get('id'))
        ans = a.get('answer')
        correct = QUESTIONS[qid]['answer']
        # compare by exact text
        if ans == correct:
            score += 1
    # save leaderboard entry
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO leaderboard (name, score, time_taken, played_at) VALUES (?, ?, ?, ?)",
                (name, score, time_taken, datetime.utcnow().isoformat()))
    db.commit()
    return jsonify({'score': score})

@app.route('/leaderboard')
def leaderboard():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT name, score, time_taken, played_at FROM leaderboard ORDER BY score DESC, time_taken ASC LIMIT 50")
    rows = cur.fetchall()
    results = []
    for r in rows:
        results.append({'name': r['name'], 'score': r['score'], 'time_taken': r['time_taken'], 'played_at': r['played_at']})
    return jsonify({'leaders': results})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
