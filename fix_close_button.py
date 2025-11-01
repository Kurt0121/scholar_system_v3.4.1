with open('templates/manage_grades.html', 'r') as f:
    content = f.read()

# Replace the old close button with Bootstrap 5 syntax
new_content = content.replace('<button type="button" class="close" data-bs-dismiss="modal">', '<button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close">')

# Remove the &times; span
new_content = new_content.replace('<span>&times;</span>', '')

with open('templates/manage_grades.html', 'w') as f:
    f.write(new_content)

print('Updated close button syntax in manage_grades.html')
