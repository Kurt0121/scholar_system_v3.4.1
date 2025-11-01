with open('templates/manage_grades.html', 'r') as f:
    content = f.read()

new_content = content.replace('data-dismiss="modal"', 'data-bs-dismiss="modal"')

with open('templates/manage_grades.html', 'w') as f:
    f.write(new_content)

print('Updated modal syntax in manage_grades.html')
