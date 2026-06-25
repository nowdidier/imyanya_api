import smtplib, ssl

s = smtplib.SMTP('smtp.gmail.com', 587, timeout=15)
s.starttls(context=ssl.create_default_context())
print(s.login('nowdidier@gmail.com', 'njgjsrhskqhxvnfg'))