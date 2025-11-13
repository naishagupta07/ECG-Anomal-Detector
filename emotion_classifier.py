import numpy as np

class EmotionClassifier:
    def __init__(self):
        self.emotions = ['Calm', 'Anxious', 'Stressed', 'Relaxed', 'Excited']
        
    def classify(self, hrv_metrics, heart_rate):
        features = self._extract_emotion_features(hrv_metrics, heart_rate)
        
        emotion, probabilities = self._rule_based_classification(features)
        
        valence, arousal = self._determine_valence_arousal(emotion, features)
        
        return {
            'emotion': emotion,
            'probabilities': probabilities,
            'valence': valence,
            'arousal': arousal,
            'features': features
        }
    
    def _extract_emotion_features(self, hrv_metrics, heart_rate):
        rmssd = hrv_metrics.get('rmssd', 30)
        sdnn = hrv_metrics.get('sdnn', 50)
        lf_hf_ratio = hrv_metrics.get('lf_hf_ratio', 1.5)
        stress_level = hrv_metrics.get('stress_level', 'Moderate')
        
        stress_score = {
            'Low': 0,
            'Moderate': 1,
            'High': 2,
            'Unknown': 1
        }.get(stress_level, 1)
        
        return {
            'heart_rate': heart_rate,
            'rmssd': rmssd,
            'sdnn': sdnn,
            'lf_hf_ratio': lf_hf_ratio,
            'stress_score': stress_score
        }
    
    def _rule_based_classification(self, features):
        hr = features['heart_rate']
        rmssd = features['rmssd']
        lf_hf_ratio = features['lf_hf_ratio']
        stress_score = features['stress_score']
        
        scores = {emotion: 0.0 for emotion in self.emotions}
        
        if hr < 65 and rmssd > 40 and stress_score == 0:
            scores['Relaxed'] = 0.7
            scores['Calm'] = 0.2
            scores['Anxious'] = 0.05
            scores['Stressed'] = 0.03
            scores['Excited'] = 0.02
            
        elif 65 <= hr <= 75 and rmssd > 30 and stress_score <= 1:
            scores['Calm'] = 0.6
            scores['Relaxed'] = 0.25
            scores['Anxious'] = 0.08
            scores['Stressed'] = 0.05
            scores['Excited'] = 0.02
            
        elif hr > 90 or stress_score >= 2:
            scores['Stressed'] = 0.5
            scores['Anxious'] = 0.3
            scores['Excited'] = 0.1
            scores['Calm'] = 0.05
            scores['Relaxed'] = 0.05
            
        elif 75 < hr <= 90 and lf_hf_ratio > 2:
            scores['Anxious'] = 0.5
            scores['Stressed'] = 0.25
            scores['Calm'] = 0.15
            scores['Excited'] = 0.07
            scores['Relaxed'] = 0.03
            
        elif hr > 85 and rmssd > 30:
            scores['Excited'] = 0.5
            scores['Anxious'] = 0.2
            scores['Calm'] = 0.15
            scores['Stressed'] = 0.1
            scores['Relaxed'] = 0.05
            
        else:
            scores['Calm'] = 0.4
            scores['Relaxed'] = 0.25
            scores['Anxious'] = 0.2
            scores['Stressed'] = 0.1
            scores['Excited'] = 0.05
        
        total = sum(scores.values())
        probabilities = {k: v/total for k, v in scores.items()}
        
        dominant_emotion = max(probabilities.items(), key=lambda x: x[1])[0]
        
        return dominant_emotion, probabilities
    
    def _determine_valence_arousal(self, emotion, features):
        emotion_map = {
            'Relaxed': ('Positive', 'Low'),
            'Calm': ('Positive', 'Low'),
            'Anxious': ('Negative', 'High'),
            'Stressed': ('Negative', 'High'),
            'Excited': ('Positive', 'High')
        }
        
        valence, arousal = emotion_map.get(emotion, ('Neutral', 'Medium'))
        
        hr = features['heart_rate']
        if hr > 100:
            arousal = 'High'
        elif hr < 60:
            arousal = 'Low'
        
        return valence, arousal
