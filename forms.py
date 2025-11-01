from flask_wtf import FlaskForm
from flask_wtf.file import FileField
from wtforms import StringField, PasswordField, DateField, DateTimeField, TextAreaField, SelectField, FloatField, IntegerField, FieldList, FormField, BooleanField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from models import User, Announcement

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=20)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = SelectField('Remember Me', choices=[(True, 'Yes'), (False, 'No')], default=False)

class ParentForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired(), Length(min=2, max=100)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(min=2, max=100)])
    middle_name = StringField('Middle Name', validators=[Length(max=100)])
    occupation = StringField('Occupation', validators=[DataRequired()])
    educational_attainment = StringField('Educational Attainment', validators=[DataRequired()])
    contact_number = StringField('Contact Number', validators=[DataRequired(), Length(min=11, max=20)])
    email = StringField('Email', validators=[Email()])
    age = IntegerField('Age', validators=[DataRequired()])
    monthly_income = FloatField('Monthly Income', validators=[DataRequired()])
    relationship = SelectField('Relationship', choices=[
        ('father', 'Father'),
        ('mother', 'Mother'),
        ('guardian', 'Guardian')
    ], validators=[DataRequired()])

class SiblingForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired(), Length(min=2, max=100)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(min=2, max=100)])
    middle_name = StringField('Middle Name', validators=[Length(max=100)])
    age = IntegerField('Age', validators=[DataRequired()])
    educational_attainment = StringField('Educational Attainment')
    school = StringField('School')
    grade_or_year_level = StringField('Grade/Year Level')
    occupation = StringField('Occupation')
    monthly_income = FloatField('Monthly Income')

class ApplicationForm(FlaskForm):
    # Scholar Information
    program = StringField('Program', validators=[DataRequired()])
    school = StringField('School', validators=[DataRequired()])
    course = StringField('Course', validators=[DataRequired()])
    year_level = StringField('Year Level', validators=[DataRequired()])
    gpa = FloatField('GPA', validators=[DataRequired()])
    
    # Parent Information
    parent = FormField(ParentForm)
    
    # Siblings Information
    siblings = FieldList(FormField(SiblingForm), min_entries=1)

class RegistrationForm(FlaskForm):
    # Account Information
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    
    # Personal Information
    first_name = StringField('First Name', validators=[DataRequired()])
    middle_name = StringField('Middle Name')
    last_name = StringField('Last Name', validators=[DataRequired()])
    name_extension = StringField('Name Extension (Jr., Sr., III, etc.)')
    birthdate = DateField('Date of Birth', validators=[DataRequired()])
    gender = SelectField('Gender', choices=[('Male', 'Male'), ('Female', 'Female')], validators=[DataRequired()])
    civil_status = SelectField('Civil Status', 
                             choices=[('Single', 'Single'), 
                                    ('Married', 'Married'),
                                    ('Widowed', 'Widowed'),
                                    ('Separated', 'Separated')],
                             validators=[DataRequired()])
    contact_number = StringField('Contact Number', validators=[DataRequired()])
    
    # Address Information
    house_number = StringField('House Number')
    street = StringField('Street')
    barangay = StringField('Barangay', validators=[DataRequired()])
    municipality = StringField('Municipality/City', validators=[DataRequired()])
    province = StringField('Province', validators=[DataRequired()])
    


    # Father's Information
    father_first_name = StringField("Father's First Name")
    father_last_name = StringField("Father's Last Name")
    father_middle_name = StringField("Father's Middle Name")
    father_occupation = StringField("Father's Occupation")
    father_contact = StringField("Father's Contact Number")

    # Mother's Information
    mother_first_name = StringField("Mother's First Name")
    mother_last_name = StringField("Mother's Last Name")
    mother_middle_name = StringField("Mother's Middle Name")
    mother_occupation = StringField("Mother's Occupation")
    mother_contact = StringField("Mother's Contact Number")

    # Guardian's Information (Optional)
    guardian_first_name = StringField("Guardian's First Name")
    guardian_last_name = StringField("Guardian's Last Name")
    guardian_middle_name = StringField("Guardian's Middle Name")
    guardian_occupation = StringField("Guardian's Occupation")
    guardian_contact = StringField("Guardian's Contact Number")
    guardian_relationship = StringField("Guardian's Relationship to Student")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is already taken. Please choose a different one.')

class AnnouncementForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(min=5, max=200)])
    content = TextAreaField('Content', validators=[DataRequired()])
    announcement_type = SelectField('Announcement Type', choices=[
        ('general', 'General Announcement'),
        ('payout', 'Payout Announcement')
    ], default='general', validators=[DataRequired()])
    when = DateTimeField('When', format='%Y-%m-%dT%H:%M')
    where = StringField('Where')
    what = StringField('What')
    is_pinned = BooleanField('Pin Announcement', default=False)

class GradesForm(FlaskForm):
    semester = SelectField('Semester', choices=[
        ('1st Semester', '1st Semester'),
        ('2nd Semester', '2nd Semester'),
        ('Summer', 'Summer')
    ], validators=[DataRequired()])
    academic_year = StringField('Academic Year (e.g., 2023-2024)', validators=[DataRequired()])
    gpa = FloatField('GPA', validators=[DataRequired()])
    grades_file = FileField('Grades File (PDF, JPG, PNG)')
