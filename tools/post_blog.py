"""
Claude 가 GitHub(cypark70-web/newhigh)의 blog/<이름>/ 폴더에 준비해 둔 글을
구글 블로그에 '이메일로 게시' 방식으로 올립니다.
사용법:  python post_blog.py tax1219      (글 하나 바로 올리기)
        python post_blog.py --queue      (blog/queue.txt 에 적힌 글 중 안 올린 것 모두 올리기,
                                          윈도우 작업 스케줄러가 30분마다 자동 실행)
(.env 의 BLOGGER_POST_EMAIL, GMAIL_ADDRESS, GMAIL_APP_PASSWORD 를 그대로 씁니다)
"""
import os, sys, smtplib, urllib.request
from email.mime.text import MIMEText
from dotenv import load_dotenv

REPO = "cypark70-web/newhigh"


def get(name, fname):
    url = f"https://raw.githubusercontent.com/{REPO}/main/blog/{name}/{fname}"
    with urllib.request.urlopen(url, timeout=20) as r:
        return r.read().decode("utf-8").strip()


def main():
    load_dotenv()
    if len(sys.argv) < 2:
        print("사용법: python post_blog.py 글이름   (예: python post_blog.py tax1219)")
        return
    if sys.argv[1] == "--queue":
        url = f"https://raw.githubusercontent.com/{REPO}/main/blog/queue.txt"
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                names = [x.strip() for x in r.read().decode("utf-8").split() if x.strip()]
        except Exception as e:
            print(f"대기 목록을 못 읽었어요: {e}")
            return
        for n in names:
            try:
                post(n)
            except Exception as e:
                print(f"'{n}' 올리기 실패: {e}")
        return
    post(sys.argv[1])


def post(name):
    mark = os.path.abspath(".posted_blogs")
    done = open(mark, encoding="utf-8").read().split() if os.path.isfile(mark) else []
    if name in done:
        return
    title, body = get(name, "title.txt"), get(name, "post.html")
    # 어느 블로그로 보낼지: blog/<이름>/target.txt 에 적힌 이름(예: health)
    # -> .env 의 BLOGGER_POST_EMAIL_HEALTH 로 보냄. 없으면 기본 BLOGGER_POST_EMAIL.
    try:
        target = get(name, "target.txt").upper()
    except Exception:
        target = ""
    to = os.getenv(f"BLOGGER_POST_EMAIL_{target}", "").strip() if target else ""
    if target and not to:
        print(f"'{name}': .env 에 BLOGGER_POST_EMAIL_{target} 가 없어서 건너뛰어요.")
        return
    to = to or os.getenv("BLOGGER_POST_EMAIL", "").strip()
    user = os.getenv("GMAIL_ADDRESS", "").strip()
    pw = os.getenv("GMAIL_APP_PASSWORD", "").replace(" ", "").strip()
    if not (to and user and pw):
        print(".env 에 블로그 이메일 설정이 없어요.")
        return
    msg = MIMEText(body, "html", "utf-8")
    msg["Subject"], msg["From"], msg["To"] = title, user, to
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=20) as sm:
        sm.login(user, pw)
        sm.sendmail(user, [to], msg.as_string())
    with open(mark, "a", encoding="utf-8") as f:
        f.write(name + "\n")
    print(f"구글 블로그({target or '기본'})에 올렸어요: {title}  (1~2분 뒤 블로그에서 확인하세요)")


if __name__ == "__main__":
    main()
