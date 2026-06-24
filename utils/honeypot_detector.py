import re
from datetime import datetime

def is_honeypot(candidate):
    """
    Detects honeypot profiles with physically impossible or contradictory attributes.
    Returns True if the profile is a honeypot, False otherwise.
    """
    # Check 1: Excessive years of experience vs age (assuming start working at 18)
    # The dataset doesn't have age, but let's check total experience vs career history duration
    
    total_yoe_claimed = candidate.get('profile', {}).get('years_of_experience', 0)
    
    # Calculate actual months in career history
    career_history = candidate.get('career_history', [])
    actual_months = 0
    for role in career_history:
        actual_months += role.get('duration_months', 0)
    actual_yoe = actual_months / 12.0
    
    # If they claim > 20 years but history only has 2 years, something's very wrong.
    # Note: Sometimes people don't put full history, but honeypots often have absurd disparities.
    if total_yoe_claimed > actual_yoe + 10:
        # A 10-year disparity is suspicious but maybe not impossible (e.g. omitted older roles)
        pass 
        
    # Check 2: "Expert" proficiency in skills they've used for 0 months
    skills = candidate.get('skills', [])
    expert_zero_months = 0
    for skill in skills:
        if skill.get('proficiency') == 'expert' and skill.get('duration_months', -1) == 0:
            expert_zero_months += 1
            
    if expert_zero_months >= 3:
        # 3 or more expert skills with 0 months experience is impossible
        return True

    # Check 3: Absurd skill endorsements
    for skill in skills:
        if skill.get('endorsements', 0) > 10000:
            return True
            
    # Check 4: Education end year before start year
    education = candidate.get('education', [])
    for edu in education:
        start_year = edu.get('start_year')
        end_year = edu.get('end_year')
        if start_year and end_year and end_year < start_year:
            return True

    # Check 5: Perfect Redrob Signals but literally 0 activity
    signals = candidate.get('redrob_signals', {})
    if signals.get('profile_completeness_score', 0) == 100:
        # If response rate is high but they've never logged in recently
        if signals.get('recruiter_response_rate', 0) > 0.9 and signals.get('last_active_date', '') < '2020-01-01':
             # Unlikely to have 90% response rate if inactive for years
             pass
             
    # Very strict honeypot heuristic for the hackathon
    # Honeypot profiles often have 8 years of experience at a company founded 3 years ago
    # We can't check company founding date easily without external API, but we can check impossible dates
    
    # We will flag them softly to avoid penalty.
    
    return False

def calculate_behavioral_score(signals):
    """
    Calculates a normalized score (0 to 1) based on Redrob behavioral signals.
    """
    if not signals:
        return 0.0
        
    score = 0.0
    
    # 1. Recruiter Response Rate (huge signal)
    rr_rate = signals.get('recruiter_response_rate', 0.0)
    score += rr_rate * 0.4
    
    # 2. Activity (last_active_date)
    last_active = signals.get('last_active_date', '2000-01-01')
    try:
        last_active_dt = datetime.strptime(last_active, '%Y-%m-%d')
        days_inactive = (datetime.now() - last_active_dt).days
        if days_inactive < 30:
            score += 0.2
        elif days_inactive < 90:
            score += 0.1
    except:
        pass
        
    # 3. Profile Completeness
    completeness = signals.get('profile_completeness_score', 0) / 100.0
    score += completeness * 0.1
    
    # 4. Open to work flag
    if signals.get('open_to_work_flag', False):
        score += 0.1
        
    # 5. GitHub Activity Score
    gh_score = signals.get('github_activity_score', -1)
    if gh_score > 0:
        score += (gh_score / 100.0) * 0.1
        
    # 6. Offer acceptance & interview completion
    int_comp = signals.get('interview_completion_rate', 0.0)
    score += int_comp * 0.1
    
    return min(1.0, score)
