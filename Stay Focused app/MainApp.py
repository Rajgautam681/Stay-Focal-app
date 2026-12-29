import random
import numpy as np 
import pandas as pd 
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler 
from sklearn.pipeline import Pipeline
from sklearn.cluster import KMeans


class StudentTrackerEngine:
    def __init__(self):
        self.subjects = ["Maths", "Physics", "Chemistry", "Science"]

        self.topics = {
            "Maths": {
                "Basic": ["Algebra", "Geometry", "Trigonometry", "Mensuration"],
                "Medium": ["Quadratic Equations", "Progressions", "Coordinate Geometry", "Probability"],
                "Hard": ["Calculus", "Vectors & 3D", "Integration", "Complex Numbers"],
                "PYQ": ["JEE Main PYQs (Last 5 Years)", "JEE Advanced PYQs", "Board PYQs"]
            },

            "Physics": {
            "Basic": ["Kinematics", "Laws of Motion", "Work Energy and Power", "Units and Measurements"],
            "Medium": ["Rotational Motion", "Thermodynamics", "Electrostatics", "Current Electricity"],
            "Hard": ["Optics", "Modern Physics", "Magnetic Effects of Current", "Electromagnetic Waves"],
            "PYQ": ["NEET PYQs", "JEE Main PYQs", "Board PYQs"]
        },
            "Chemistry": {
                "Basic": ["Mole Concept", "Stoichiometry", "Atomic Structure", "Periodic Table"],
                "Medium": ["Organic Reactions", "Chemical Bonding", "Equilibrium", "Electrochemistry"],
                "Hard": ["Coordination Compounds", "Chemical Kinetics", "Thermodynamics (Chem)", "Biomolecules"],
                "PYQ": ["NEET PYQs", "JEE Advanced PYQs", "NCERT Exemplar"]
        },

            "Science": {"Basic": ["Scientific Method", "General Science", "Scientific Method", "Biology Basics"],
            "Medium": ["Human Physiology", "Plant Physiology", "Environment", "Force and Pressure"],
            "Hard": ["Genetics & Evolution", "Cell Biology", "Cell Structure & Function", "Light & Reflection"],
            "PYQ": ["Olympiad PYQs", "NTSE PYQs", "Science Olympiad Foundation (SOF) PYQs"]
        },

        }

    def generate_unique_code(self , name, student_class, existing_records ):

        for records in existing_records:
            if records['Name'].strip().lower() == name.strip().lower() and records['Class'] == student_class:
                return records['Code']

        else:
            prefix =  name.strip()[:3].upper()
            num = random.randint(100, 999)
            return f"{prefix}-{student_class}-{num}"

            
    def predict_next_test (self, user_df):

        X = user_df[['Test_No']]
        Y = user_df['Average']

        model = Pipeline([
            ('Scaler', StandardScaler()),
            ('lr', LinearRegression())
             
        ])

        model.fit(X, Y)

        next_test = int(user_df['Test_No'].max())+1
        pred_test = model.predict([[next_test]])
        final_score = round(float(np.clip(pred_test[0], 0, 100)), 2)
        return final_score


    def build_study_todo(self, latest_row, target_marks):

        task_with_gap = []

        for sub in self.subjects:
            current_marks = latest_row[sub]
            gap = target_marks - current_marks

            if gap <= 0:
                topic = self.topics[sub]['PYQ']
            elif gap > 25:
                topic = self.topics[sub]['Basic']
            elif gap > 10:
                topic = self.topics[sub]['Medium']
            elif gap > 5:
                topic = self.topics[sub]['Hard']
            else:
                topic = self.topics[sub]['PYQ']

         
            clean_topics = ", ".join(topic)
            if gap <= 0:
                task_str = f"{sub} (Strong! Target Achieved): 20 min revision — {clean_topics}"
            else:
                hour = round(gap / 10, 1)
                task_str = f"{sub} (Gap: {gap} Marks): {hour} hrs focused study needed ~ {clean_topics}"

            task_with_gap.append((gap, task_str))

        task_with_gap.sort(key=lambda x: x[0], reverse=True)
        return [task for _, task in task_with_gap]
        
    def cluster_students(self,class_df):

        data = class_df[self.subjects]

        scale = StandardScaler()
        data_scaled = scale.fit_transform(data)

        kmean = KMeans(n_clusters=3, random_state=42, n_init= 10 )

        class_df['Cluster'] = kmean.fit_predict(data_scaled)

        class_df.groupby('Cluster')['Average'].mean().sort_values()
        sorted_ids = class_df.groupby('Cluster')['Average'].mean().sort_values().index.tolist()
        names = ['Need Help', 'Average', 'Strong']
        label_map = {cluster_id: label for cluster_id, label in zip(sorted_ids, names)}
        class_df['Group'] = class_df['Cluster'].map(label_map)
        class_df = class_df.drop(columns=['Cluster'])

        return class_df

        
