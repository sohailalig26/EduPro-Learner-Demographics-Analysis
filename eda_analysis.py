"""Reproducible standalone EDA script for EduPro Online Platform dataset."""
from pathlib import Path
import pandas as pd

XLSX = Path(__file__).parent / 'EduPro_Dataset_Analysis.xlsx'
users = pd.read_excel(XLSX, sheet_name='Users')
courses = pd.read_excel(XLSX, sheet_name='Courses')
teachers = pd.read_excel(XLSX, sheet_name='Teachers')
txns = pd.read_excel(XLSX, sheet_name='Transactions')

users['AgeGroup'] = pd.cut(users['Age'], bins=[0, 17, 25, 35, 45, 120], labels=['<18', '18–25', '26–35', '36–45', '45+'])
txns['TransactionDate'] = pd.to_datetime(txns['TransactionDate'])
df = txns.merge(users[['UserID', 'Age', 'Gender', 'AgeGroup']], on='UserID', how='inner').merge(courses, on='CourseID', how='inner')

assert len(df) == len(txns), 'Referential integrity mismatch!'
print(f'Verified {len(df):,} enrollments across {users["UserID"].nunique():,} users, {courses["CourseID"].nunique()} courses, {teachers["TeacherID"].nunique()} teachers.')
print('\nEnrollments by Age Group:\n', df['AgeGroup'].value_counts().sort_index())
print('\nEnrollments by Gender:\n', df['Gender'].value_counts())
print('\nEnrollments by Course Category:\n', df['CourseCategory'].value_counts())
print('\nEnrollments by Course Type:\n', df['CourseType'].value_counts())
print('\nEnrollments by Course Level:\n', df['CourseLevel'].value_counts())

uc = df.groupby('UserID').size().sort_values(ascending=False)
top20 = int(round(0.20 * len(uc)))
print(f'\nAvg courses/learner: {len(df)/len(uc):.2f} | Median: {uc.median():.0f} | 1-course share: {(uc==1).mean()*100:.1f}%')
print(f'Top 20% ({top20}) learners share: {uc.iloc[:top20].sum()/len(df)*100:.1f}%')
