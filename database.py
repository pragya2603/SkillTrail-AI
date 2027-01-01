import sqlite3

def connect_database():
    return sqlite3.connect("skilltrail.db")

def create_table():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS learning_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_name TEXT NOT NULL,
        subject TEXT NOT NULL, topic TEXT NOT NULL)""")
    connection.commit(); connection.close()

def save_session(user_name,subject,topic):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("INSERT INTO learning_sessions (user_name,subject,topic) VALUES (?,?,?)",(user_name,subject,topic))
    connection.commit(); session_id=cursor.lastrowid; connection.close(); return session_id

def get_sessions():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("SELECT * FROM learning_sessions ORDER BY id"); rows=cursor.fetchall()
    connection.close(); return rows

def create_attempts_table():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS quiz_attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, session_id INTEGER NOT NULL,
        question TEXT NOT NULL, selected_answer TEXT NOT NULL,
        correct_answer TEXT NOT NULL, is_correct INTEGER NOT NULL,
        FOREIGN KEY(session_id) REFERENCES learning_sessions(id))""")
    connection.commit(); connection.close()

def save_attempt(session_id,question,selected_answer,correct_answer,is_correct):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""INSERT INTO quiz_attempts
        (session_id,question,selected_answer,correct_answer,is_correct) VALUES (?,?,?,?,?)""",
        (session_id,question,selected_answer,correct_answer,int(bool(is_correct))))
    connection.commit(); connection.close()

def get_mistakes():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("SELECT question,selected_answer,correct_answer FROM quiz_attempts WHERE is_correct=0 ORDER BY id DESC")
    rows=cursor.fetchall(); connection.close(); return rows

def get_topic_performance():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""SELECT learning_sessions.topic,COUNT(quiz_attempts.id),SUM(quiz_attempts.is_correct),
        COUNT(quiz_attempts.id)-SUM(quiz_attempts.is_correct) FROM learning_sessions
        JOIN quiz_attempts ON learning_sessions.id=quiz_attempts.session_id
        GROUP BY learning_sessions.topic ORDER BY learning_sessions.topic""")
    rows=cursor.fetchall(); connection.close(); return rows

def get_mistakes_by_topic(topic):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""SELECT DISTINCT old.question FROM quiz_attempts AS old
        JOIN learning_sessions ON old.session_id=learning_sessions.id
        WHERE learning_sessions.topic=? AND old.is_correct=0 AND NOT EXISTS (
        SELECT 1 FROM quiz_attempts AS new JOIN learning_sessions AS ns ON new.session_id=ns.id
        WHERE new.question=old.question AND ns.topic=? AND new.is_correct=1 AND new.id>old.id)
        ORDER BY old.question""",(topic,topic))
    rows=cursor.fetchall(); connection.close(); return rows

def get_progress_data():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("SELECT COUNT(*),COALESCE(SUM(is_correct),0) FROM quiz_attempts")
    total,correct=cursor.fetchone()
    cursor.execute("""SELECT ls.id,ls.topic,COUNT(qa.id),COALESCE(SUM(qa.is_correct),0)
        FROM learning_sessions ls JOIN quiz_attempts qa ON qa.session_id=ls.id
        GROUP BY ls.id,ls.topic ORDER BY ls.id""")
    sessions=cursor.fetchall()
    cursor.execute("""SELECT ls.topic,COUNT(qa.id),COALESCE(SUM(qa.is_correct),0)
        FROM learning_sessions ls JOIN quiz_attempts qa ON qa.session_id=ls.id
        GROUP BY ls.topic ORDER BY ls.topic""")
    topics=cursor.fetchall(); connection.close()
    return {"total_questions":total or 0,"correct_answers":correct or 0,"sessions":sessions,"topics":topics}

def create_roadmap_table():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS roadmap_progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,user_name TEXT NOT NULL,topic TEXT NOT NULL,
        completed INTEGER NOT NULL DEFAULT 0,completed_at TEXT,UNIQUE(user_name,topic))""")
    connection.commit(); connection.close()

def get_roadmap_progress(user_name):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("SELECT topic,completed,completed_at FROM roadmap_progress WHERE user_name=?",(user_name,))
    rows=cursor.fetchall(); connection.close()
    return {r[0]:{"completed":bool(r[1]),"completed_at":r[2]} for r in rows}

def mark_roadmap_topic_completed(user_name,topic):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""INSERT INTO roadmap_progress(user_name,topic,completed,completed_at)
        VALUES(?,?,1,datetime('now','localtime')) ON CONFLICT(user_name,topic) DO UPDATE SET
        completed=1,completed_at=datetime('now','localtime')""",(user_name,topic))
    connection.commit(); connection.close()

def get_unresolved_mistakes_detailed():
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""SELECT ls.topic,qa.question,qa.selected_answer,qa.correct_answer
        FROM quiz_attempts qa JOIN learning_sessions ls ON ls.id=qa.session_id
        WHERE qa.is_correct=0 AND NOT EXISTS (
        SELECT 1 FROM quiz_attempts later_qa JOIN learning_sessions later_ls ON later_ls.id=later_qa.session_id
        WHERE later_qa.question=qa.question AND later_ls.topic=ls.topic AND later_qa.id>qa.id AND later_qa.is_correct=1)
        AND qa.id=(SELECT MAX(latest_qa.id) FROM quiz_attempts latest_qa
        JOIN learning_sessions latest_ls ON latest_ls.id=latest_qa.session_id
        WHERE latest_qa.question=qa.question AND latest_ls.topic=ls.topic)
        ORDER BY ls.topic,qa.id DESC""")
    rows=cursor.fetchall(); connection.close(); return rows

def get_user_learning_context(user_name):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""SELECT ls.topic,COUNT(qa.id),COALESCE(SUM(qa.is_correct),0)
        FROM learning_sessions ls LEFT JOIN quiz_attempts qa ON qa.session_id=ls.id
        WHERE ls.user_name=? AND ls.subject='Python' GROUP BY ls.topic ORDER BY ls.topic""",(user_name,))
    topic_rows=cursor.fetchall()
    cursor.execute("""SELECT ls.topic,qa.question,qa.selected_answer,qa.correct_answer
        FROM quiz_attempts qa JOIN learning_sessions ls ON ls.id=qa.session_id
        WHERE ls.user_name=? AND ls.subject='Python' AND qa.is_correct=0 AND NOT EXISTS (
        SELECT 1 FROM quiz_attempts later_qa JOIN learning_sessions later_ls ON later_ls.id=later_qa.session_id
        WHERE later_ls.user_name=ls.user_name AND later_qa.question=qa.question AND later_ls.topic=ls.topic
        AND later_qa.id>qa.id AND later_qa.is_correct=1)
        AND qa.id=(SELECT MAX(latest_qa.id) FROM quiz_attempts latest_qa
        JOIN learning_sessions latest_ls ON latest_ls.id=latest_qa.session_id
        WHERE latest_ls.user_name=ls.user_name AND latest_qa.question=qa.question AND latest_ls.topic=ls.topic)
        ORDER BY qa.id DESC LIMIT 10""",(user_name,))
    mistake_rows=cursor.fetchall(); connection.close()
    topics=[{"topic":t,"questions_attempted":n,"correct_answers":c,"accuracy_percent":round(c/n*100,1) if n else 0} for t,n,c in topic_rows]
    mistakes=[{"topic":t,"question":q,"student_answer":s,"correct_answer":c} for t,q,s,c in mistake_rows]
    return {"topics":topics,"unresolved_mistakes":mistakes}

def get_user_dashboard_data(user_name):
    connection=connect_database(); cursor=connection.cursor()
    cursor.execute("""SELECT COUNT(qa.id),COALESCE(SUM(qa.is_correct),0),COUNT(DISTINCT ls.id)
        FROM learning_sessions ls JOIN quiz_attempts qa ON qa.session_id=ls.id
        WHERE ls.user_name=? AND ls.subject='Python'""",(user_name,))
    total,correct,sessions_count=cursor.fetchone()
    cursor.execute("""SELECT ls.topic,COUNT(qa.id),COALESCE(SUM(qa.is_correct),0)
        FROM learning_sessions ls JOIN quiz_attempts qa ON qa.session_id=ls.id
        WHERE ls.user_name=? AND ls.subject='Python' GROUP BY ls.topic ORDER BY ls.topic""",(user_name,))
    topic_rows=cursor.fetchall()
    cursor.execute("""SELECT ls.id,ls.topic,COUNT(qa.id),COALESCE(SUM(qa.is_correct),0),MIN(qa.id)
        FROM learning_sessions ls JOIN quiz_attempts qa ON qa.session_id=ls.id
        WHERE ls.user_name=? AND ls.subject='Python' GROUP BY ls.id,ls.topic ORDER BY MIN(qa.id)""",(user_name,))
    session_rows=cursor.fetchall(); connection.close()
    topics=[{"topic":t,"total_questions":n,"correct_answers":c,"incorrect_answers":n-c,
        "accuracy_percent":round(c/n*100,1) if n else 0} for t,n,c in topic_rows]
    sessions=[{"session_id":sid,"topic":t,"total_questions":n,"correct_answers":c,
        "accuracy_percent":round(c/n*100,1) if n else 0} for sid,t,n,c,_ in session_rows]
    total=total or 0; correct=correct or 0
    return {"total_questions":total,"correct_answers":correct,"incorrect_answers":total-correct,
        "total_quiz_sessions":sessions_count or 0,"overall_accuracy":round(correct/total*100,1) if total else 0,
        "topics":topics,"sessions":sessions}
