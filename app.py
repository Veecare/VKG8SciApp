import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import math
import pandas as pd

# Set page config
st.set_page_config(
    page_title="NGSS Grade 8 Physics Simulations",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}
.standard-header {
    font-size: 1.5rem;
    color: #ff7f0e;
    margin: 1rem 0;
}
.concept-box {
    background-color: #f0f8ff;
    padding: 1rem;
    border-radius: 0.5rem;
    border-left: 4px solid #1f77b4;
    margin: 1rem 0;
}
.simulation-box {
    background-color: #f8f9fa;
    padding: 1.5rem;
    border-radius: 0.8rem;
    border: 2px solid #dee2e6;
    margin: 1rem 0;
}
.question-box {
    background-color: #fff3cd;
    padding: 1rem;
    border-radius: 0.5rem;
    border-left: 4px solid #ffc107;
    margin: 0.5rem 0;
}
.answer-correct {
    background-color: #d4edda;
    padding: 0.5rem;
    border-radius: 0.3rem;
    color: #155724;
}
.answer-incorrect {
    background-color: #f8d7da;
    padding: 0.5rem;
    border-radius: 0.3rem;
    color: #721c24;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state for quiz tracking
def initialize_session_state():
    if 'quiz_scores' not in st.session_state:
        st.session_state.quiz_scores = {}
    if 'current_answers' not in st.session_state:
        st.session_state.current_answers = {}

# Study notes data structure
STUDY_NOTES = {
    "MS-PS2-1": {
        "title": "Newton's Third Law and Collisions",
        "content": """
        **Newton's Third Law**: For every action, there is an equal and opposite reaction.
        
        **Key Concepts:**
        - Forces always come in pairs
        - Action-reaction pairs act on different objects
        - Forces are equal in magnitude but opposite in direction
        - Applications in collision scenarios and rocket propulsion
        
        **Real-world Examples:**
        - Walking: You push backward on ground, ground pushes forward on you
        - Swimming: You push water backward, water pushes you forward
        - Car crashes: Both vehicles experience equal force but opposite direction
        """
    },
    "MS-PS2-2": {
        "title": "Forces, Mass, and Motion (Newton's Second Law)",
        "content": """
        **Newton's Second Law**: F = ma (Force = mass × acceleration)
        
        **Key Concepts:**
        - Net force determines acceleration
        - More mass requires more force for same acceleration
        - Acceleration is directly proportional to net force
        - Acceleration is inversely proportional to mass
        
        **Applications:**
        - Heavier objects need more force to accelerate
        - Same force produces less acceleration on heavier objects
        - Multiple forces combine to create net force
        """
    },
    "MS-PS2-3": {
        "title": "Electric and Magnetic Forces",
        "content": """
        **Electric Forces:**
        - Like charges repel, unlike charges attract
        - Stronger with more charge, weaker with distance
        - Force depends on amount of charge and distance between charges
        
        **Magnetic Forces:**
        - Like poles repel, unlike poles attract
        - Magnetic field strength affects force magnitude
        - Distance affects magnetic force strength
        
        **Factors Affecting Strength:**
        - Amount of charge/magnetic field strength
        - Distance between objects
        - Medium between objects
        """
    },
    "MS-PS2-4": {
        "title": "Gravitational Forces",
        "content": """
        **Universal Gravitation:**
        - All objects with mass attract each other
        - Gravitational force is always attractive (never repulsive)
        - Depends on masses of both objects
        - Decreases with distance squared
        
        **Key Points:**
        - Larger masses create stronger gravitational pull
        - Earth's gravity gives objects weight
        - Moon's gravity affects ocean tides
        - Planets orbit sun due to gravitational attraction
        """
    },
    "MS-PS2-5": {
        "title": "Force Fields and Non-Contact Forces",
        "content": """
        **Force Fields:**
        - Regions where forces can be exerted without direct contact
        - Invisible but detectable through their effects
        - Examples: gravitational, electric, magnetic fields
        
        **Evidence of Fields:**
        - Iron filings show magnetic field patterns
        - Charged objects affect nearby materials
        - Objects fall toward Earth without touching it
        - Compass needles align with magnetic fields
        """
    },
    "MS-PS3-1": {
        "title": "Kinetic Energy Relationships",
        "content": """
        **Kinetic Energy Formula**: KE = ½mv²
        
        **Key Relationships:**
        - Kinetic energy increases with mass (linear relationship)
        - Kinetic energy increases with speed squared (quadratic relationship)
        - Doubling speed quadruples kinetic energy
        - Doubling mass doubles kinetic energy
        
        **Applications:**
        - Moving vehicles have kinetic energy
        - Faster objects have much more energy
        - Heavier objects at same speed have more energy
        """
    },
    "MS-PS3-2": {
        "title": "Potential Energy in Systems",
        "content": """
        **Potential Energy:**
        - Stored energy due to position or arrangement
        - Can be converted to kinetic energy
        - Gravitational PE = mgh
        - Elastic PE in springs and stretched materials
        
        **System Changes:**
        - Lifting objects increases gravitational PE
        - Stretching springs increases elastic PE
        - Separating magnets increases magnetic PE
        - Energy is conserved in isolated systems
        """
    },
    "MS-PS4-1": {
        "title": "Wave Properties and Energy",
        "content": """
        **Wave Properties:**
        - Amplitude: maximum displacement from rest position
        - Wavelength: distance between identical points on wave
        - Frequency: number of waves per second
        - Period: time for one complete wave
        
        **Energy-Amplitude Relationship:**
        - Energy is proportional to amplitude squared
        - Larger amplitude = more energy
        - Examples: louder sounds, brighter light, bigger ocean waves
        """
    },
    "MS-PS4-2": {
        "title": "Wave Interactions with Materials",
        "content": """
        **Wave Behaviors:**
        - **Reflection**: waves bounce off surfaces
        - **Absorption**: materials take in wave energy
        - **Transmission**: waves pass through materials
        
        **Material Properties:**
        - Transparent materials transmit light
        - Opaque materials absorb or reflect light
        - Smooth surfaces reflect better than rough ones
        - Different materials affect waves differently
        """
    }
}

# Quiz questions with detailed mark schemes
QUIZ_DATA = {
    "MS-PS2-1": {
        "questions": [
            {
                "q": "A rocket launches by expelling hot gases downward. According to Newton's Third Law, what happens to the rocket?",
                "options": ["The rocket moves upward", "The rocket moves downward", "The rocket stays stationary", "The rocket spins in circles"],
                "correct": 0,
                "explanation": "Newton's Third Law states that for every action there is an equal and opposite reaction. The rocket pushes gases down (action), so the gases push the rocket up (reaction)."
            },
            {
                "q": "In a collision between a small car and a large truck, which statement is correct according to Newton's Third Law?",
                "options": ["The truck exerts more force on the car", "The car exerts more force on the truck", "Both exert equal forces on each other", "No forces are involved"],
                "correct": 2,
                "explanation": "Newton's Third Law states that action-reaction forces are always equal in magnitude. Both vehicles exert the same force on each other, but effects differ due to different masses."
            },
            {
                "q": "When you walk forward, you push backward on the ground. What does the ground do in response?",
                "options": ["Pushes backward on you", "Pushes forward on you", "Pushes downward on you", "Does nothing"],
                "correct": 1,
                "explanation": "The ground pushes forward on you with equal force. This forward force from the ground is what propels you forward when walking."
            },
            {
                "q": "A swimmer moves forward by pushing water backward. This demonstrates Newton's Third Law because:",
                "options": ["Water is wet", "The swimmer is stronger than water", "Water pushes forward on the swimmer", "Swimming requires energy"],
                "correct": 2,
                "explanation": "The swimmer pushes water backward (action), and the water pushes the swimmer forward (reaction) with equal force."
            },
            {
                "q": "In space, how can an astronaut change direction without touching anything solid?",
                "options": ["By throwing an object in the opposite direction", "By swimming motions", "By spinning around", "It's impossible"],
                "correct": 0,
                "explanation": "By throwing an object in one direction (action), the astronaut experiences an equal and opposite force (reaction) that moves them in the opposite direction."
            }
        ]
    },
    "MS-PS2-2": {
        "questions": [
            {
                "q": "According to Newton's Second Law (F=ma), if you double the force applied to an object, what happens to its acceleration?",
                "options": ["Stays the same", "Doubles", "Halves", "Quadruples"],
                "correct": 1,
                "explanation": "F=ma shows acceleration is directly proportional to force. If force doubles and mass stays constant, acceleration doubles."
            },
            {
                "q": "Two objects receive the same force. Object A has twice the mass of Object B. How do their accelerations compare?",
                "options": ["A accelerates twice as much as B", "B accelerates twice as much as A", "They accelerate equally", "A doesn't accelerate"],
                "correct": 1,
                "explanation": "From F=ma, acceleration = F/m. With the same force, the object with half the mass (B) will have twice the acceleration."
            },
            {
                "q": "A 2 kg object experiences a net force of 10 N. What is its acceleration?",
                "options": ["5 m/s²", "10 m/s²", "20 m/s²", "2 m/s²"],
                "correct": 0,
                "explanation": "Using F=ma: a = F/m = 10 N / 2 kg = 5 m/s²"
            },
            {
                "q": "If multiple forces act on an object, which force determines its acceleration?",
                "options": ["The largest force", "The smallest force", "The net force (sum of all forces)", "The first force applied"],
                "correct": 2,
                "explanation": "Newton's Second Law uses net force. All forces must be added vectorially to find the net force, which determines acceleration."
            },
            {
                "q": "Why do car manufacturers make cars with 'crumple zones' that deform in crashes?",
                "options": ["To make cars lighter", "To increase the time of collision, reducing force", "To make repairs easier", "To save money"],
                "correct": 1,
                "explanation": "Crumple zones increase collision time. Since impulse (F×t) equals change in momentum, longer time means smaller force, reducing injury."
            }
        ]
    },
    "MS-PS2-3": {
        "questions": [
            {
                "q": "What happens to the electric force between two charged objects when the distance between them is doubled?",
                "options": ["Force doubles", "Force halves", "Force becomes 1/4 as strong", "Force quadruples"],
                "correct": 2,
                "explanation": "Electric force follows inverse square law: F ∝ 1/r². When distance doubles, force becomes (1/2)² = 1/4 as strong."
            },
            {
                "q": "Two magnets attract each other. What happens to the magnetic force when you triple the distance between them?",
                "options": ["Force becomes 1/3 as strong", "Force becomes 1/9 as strong", "Force triples", "Force stays the same"],
                "correct": 1,
                "explanation": "Magnetic force also follows inverse square law. When distance triples, force becomes (1/3)² = 1/9 as strong."
            },
            {
                "q": "Which factor does NOT affect the strength of electric force between two charged objects?",
                "options": ["Amount of charge on each object", "Distance between objects", "Mass of the objects", "The medium between objects"],
                "correct": 2,
                "explanation": "Electric force depends on charge amounts, distance, and medium, but NOT on the masses of the objects."
            },
            {
                "q": "Like charges (both positive or both negative) will:",
                "options": ["Attract each other", "Repel each other", "Have no effect on each other", "Create a magnetic field"],
                "correct": 1,
                "explanation": "Like charges repel each other, while unlike charges attract. This is a fundamental property of electric charges."
            },
            {
                "q": "If you double the amount of charge on both objects, how does the electric force change?",
                "options": ["Doubles", "Quadruples", "Halves", "Stays the same"],
                "correct": 1,
                "explanation": "Electric force is proportional to the product of charges (q₁ × q₂). Doubling both charges makes the product 4 times larger."
            }
        ]
    },
    "MS-PS2-4": {
        "questions": [
            {
                "q": "Gravitational force is always:",
                "options": ["Repulsive", "Attractive", "Sometimes attractive, sometimes repulsive", "Depends on the objects"],
                "correct": 1,
                "explanation": "Gravitational force is always attractive. All objects with mass attract each other - gravity never repels."
            },
            {
                "q": "What would happen to Earth's gravitational pull if Earth's mass doubled but its size stayed the same?",
                "options": ["Gravity would double", "Gravity would quadruple", "Gravity would halve", "Gravity would stay the same"],
                "correct": 0,
                "explanation": "Gravitational force is proportional to mass. If Earth's mass doubles, gravitational force doubles."
            },
            {
                "q": "Why does the Moon orbit Earth rather than flying off into space?",
                "options": ["Earth's magnetic field holds it", "Gravitational attraction between Earth and Moon", "The Moon has no choice", "Air resistance slows it down"],
                "correct": 1,
                "explanation": "Gravitational attraction between Earth and Moon provides the centripetal force needed to keep the Moon in orbit."
            },
            {
                "q": "Two objects have the same mass. If the distance between them is cut in half, what happens to the gravitational force?",
                "options": ["Doubles", "Quadruples", "Halves", "Becomes 1/4 as strong"],
                "correct": 1,
                "explanation": "Gravitational force follows inverse square law: F ∝ 1/r². When distance halves, force becomes (1/0.5)² = 4 times stronger."
            },
            {
                "q": "Which statement about gravity is correct?",
                "options": ["Only Earth has gravity", "Gravity only affects very heavy objects", "All objects with mass have gravitational attraction", "Gravity doesn't work in space"],
                "correct": 2,
                "explanation": "Universal gravitation means ALL objects with mass attract each other, regardless of size, and gravity works everywhere in the universe."
            }
        ]
    },
    "MS-PS2-5": {
        "questions": [
            {
                "q": "What is the best evidence that magnetic fields exist around a magnet?",
                "options": ["Magnets are made of metal", "Iron filings form patterns around magnets", "Magnets are heavy", "Magnets are cold"],
                "correct": 1,
                "explanation": "Iron filings align with magnetic field lines, making the invisible magnetic field visible and providing direct evidence of its existence."
            },
            {
                "q": "How can you demonstrate that electric fields exist around a charged object?",
                "options": ["The object glows", "Small bits of paper are attracted to it", "It becomes heavier", "It changes color"],
                "correct": 1,
                "explanation": "A charged object will attract small pieces of paper or other light materials, showing the electric field extends beyond the object."
            },
            {
                "q": "Objects falling toward Earth without being pushed demonstrates:",
                "options": ["Air pressure", "Magnetism", "Gravitational field", "Electric field"],
                "correct": 2,
                "explanation": "Objects falling show that Earth's gravitational field extends through space, exerting force without direct contact."
            },
            {
                "q": "A compass needle points north because:",
                "options": ["It's made of iron", "Earth's magnetic field affects it", "It's attracted to the North Pole", "Air currents move it"],
                "correct": 1,
                "explanation": "The compass needle aligns with Earth's magnetic field lines, demonstrating that magnetic fields can exert forces at a distance."
            },
            {
                "q": "Which is NOT evidence of a force field?",
                "options": ["Hair standing up near a charged balloon", "Iron filings around a magnet", "A ball rolling down a ramp", "Objects falling to the ground"],
                "correct": 2,
                "explanation": "A ball rolling down a ramp involves contact forces (friction, normal force). The others demonstrate non-contact field forces."
            }
        ]
    },
    "MS-PS3-1": {
        "questions": [
            {
                "q": "The kinetic energy formula is KE = ½mv². If you double an object's speed, its kinetic energy:",
                "options": ["Doubles", "Quadruples", "Stays the same", "Halves"],
                "correct": 1,
                "explanation": "Since KE ∝ v², doubling speed means KE becomes (2v)² = 4v², so kinetic energy quadruples."
            },
            {
                "q": "Two objects move at the same speed. Object A has twice the mass of Object B. How do their kinetic energies compare?",
                "options": ["A has twice the kinetic energy of B", "B has twice the kinetic energy of A", "They have equal kinetic energy", "A has four times the kinetic energy of B"],
                "correct": 0,
                "explanation": "Since KE = ½mv² and speed is the same, the object with twice the mass has twice the kinetic energy."
            },
            {
                "q": "A 2 kg object moving at 4 m/s has how much kinetic energy?",
                "options": ["8 J", "16 J", "32 J", "4 J"],
                "correct": 1,
                "explanation": "KE = ½mv² = ½(2 kg)(4 m/s)² = ½(2)(16) = 16 J"
            },
            {
                "q": "Which change would increase an object's kinetic energy the most?",
                "options": ["Doubling its mass", "Doubling its speed", "Halving its mass", "Halving its speed"],
                "correct": 1,
                "explanation": "Doubling speed quadruples kinetic energy (speed squared effect), while doubling mass only doubles kinetic energy."
            },
            {
                "q": "A graph of kinetic energy vs. speed would show:",
                "options": ["A straight line", "A curved line (parabola)", "A horizontal line", "A vertical line"],
                "correct": 1,
                "explanation": "Since KE ∝ v², the relationship is quadratic, producing a parabolic curve when graphed."
            }
        ]
    },
    "MS-PS3-2": {
        "questions": [
            {
                "q": "Gravitational potential energy depends on:",
                "options": ["Mass only", "Height only", "Mass and height", "Speed only"],
                "correct": 2,
                "explanation": "Gravitational PE = mgh, so it depends on both mass (m) and height (h), as well as gravitational acceleration (g)."
            },
            {
                "q": "When you lift a book from the floor to a shelf, you:",
                "options": ["Decrease its potential energy", "Increase its potential energy", "Convert kinetic to potential energy", "Destroy energy"],
                "correct": 1,
                "explanation": "Lifting increases the book's height, which increases its gravitational potential energy (PE = mgh)."
            },
            {
                "q": "A compressed spring has:",
                "options": ["Kinetic energy", "Elastic potential energy", "No energy", "Heat energy"],
                "correct": 1,
                "explanation": "A compressed or stretched spring stores elastic potential energy due to its deformed position."
            },
            {
                "q": "In a pendulum at its highest point, the energy is mostly:",
                "options": ["Kinetic", "Potential", "Heat", "Lost"],
                "correct": 1,
                "explanation": "At the highest point, the pendulum momentarily stops, so kinetic energy is zero and energy is all potential."
            },
            {
                "q": "When objects in a system change their arrangement, the system's potential energy:",
                "options": ["Always increases", "Always decreases", "Can increase or decrease", "Stays constant"],
                "correct": 2,
                "explanation": "Potential energy can increase or decrease depending on how objects move relative to each other and the forces between them."
            }
        ]
    },
    "MS-PS4-1": {
        "questions": [
            {
                "q": "The amplitude of a wave is:",
                "options": ["The distance between wave crests", "The maximum displacement from the rest position", "How fast the wave travels", "The number of waves per second"],
                "correct": 1,
                "explanation": "Amplitude is the maximum displacement of the wave from its rest (equilibrium) position."
            },
            {
                "q": "If a wave's amplitude doubles, its energy:",
                "options": ["Doubles", "Quadruples", "Halves", "Stays the same"],
                "correct": 1,
                "explanation": "Wave energy is proportional to amplitude squared (E ∝ A²). Doubling amplitude quadruples the energy."
            },
            {
                "q": "Which wave property is directly related to the energy carried by the wave?",
                "options": ["Wavelength", "Frequency", "Amplitude", "Speed"],
                "correct": 2,
                "explanation": "Amplitude is directly related to wave energy. Larger amplitude means more energy carried by the wave."
            },
            {
                "q": "A louder sound wave has:",
                "options": ["Higher frequency", "Lower frequency", "Greater amplitude", "Smaller amplitude"],
                "correct": 2,
                "explanation": "Loudness corresponds to amplitude. Louder sounds have greater amplitude, carrying more energy."
            },
            {
                "q": "The mathematical relationship between wave energy (E) and amplitude (A) is:",
                "options": ["E ∝ A", "E ∝ A²", "E ∝ 1/A", "E ∝ 1/A²"],
                "correct": 1,
                "explanation": "Wave energy is proportional to the square of the amplitude (E ∝ A²). This is a fundamental property of waves."
            }
        ]
    },
    "MS-PS4-2": {
        "questions": [
            {
                "q": "When light hits a mirror, it is mostly:",
                "options": ["Absorbed", "Reflected", "Transmitted", "Destroyed"],
                "correct": 1,
                "explanation": "Mirrors are designed to reflect light waves. Most of the light bounces off rather than being absorbed or transmitted."
            },
            {
                "q": "When light passes through clear glass, it is:",
                "options": ["Absorbed", "Reflected", "Transmitted", "Scattered"],
                "correct": 2,
                "explanation": "Clear glass transmits light, allowing it to pass through with minimal absorption or reflection."
            },
            {
                "q": "A black object appears black because it:",
                "options": ["Reflects all colors", "Absorbs all colors", "Transmits all colors", "Creates black light"],
                "correct": 1,
                "explanation": "Black objects absorb most wavelengths of light, so very little light is reflected back to our eyes."
            },
            {
                "q": "Sound waves can be:",
                "options": ["Only reflected", "Only absorbed", "Only transmitted", "Reflected, absorbed, or transmitted"],
                "correct": 3,
                "explanation": "Like light, sound waves can be reflected (echo), absorbed (by soft materials), or transmitted (through materials)."
            },
            {
                "q": "Which material would best absorb sound waves?",
                "options": ["Hard concrete wall", "Soft foam padding", "Glass window", "Metal sheet"],
                "correct": 1,
                "explanation": "Soft, porous materials like foam absorb sound energy better than hard, smooth surfaces that reflect sound."
            }
        ]
    }
}

def main():
    initialize_session_state()
    
    st.markdown('<h1 class="main-header">⚛️ NGSS Grade 8 Physical Science Simulations</h1>', unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("📚 Navigation")
    page = st.sidebar.selectbox(
        "Choose a section:",
        ["Home", "Study Notes", "Simulations", "Practice Quiz", "Quiz Results"]
    )
    
    if page == "Home":
        show_home_page()
    elif page == "Study Notes":
        show_study_notes()
    elif page == "Simulations":
        show_simulations()
    elif page == "Practice Quiz":
        show_quiz()
    elif page == "Quiz Results":
        show_quiz_results()

def show_home_page():
    st.markdown("""
    ## Welcome to NGSS Grade 8 Physical Science Learning Center! 🎓
    
    This interactive app covers all the essential physics standards for Grade 8 students. 
    Explore concepts through simulations, study comprehensive notes, and test your knowledge!
    
    ### 📋 Standards Covered:
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Forces and Motion:**
        - MS-PS2-1: Newton's Third Law & Collisions
        - MS-PS2-2: Force, Mass, and Acceleration  
        - MS-PS2-3: Electric & Magnetic Forces
        - MS-PS2-4: Gravitational Forces
        - MS-PS2-5: Force Fields
        """)
    
    with col2:
        st.markdown("""
        **Energy and Waves:**
        - MS-PS3-1: Kinetic Energy Relationships
        - MS-PS3-2: Potential Energy Systems
        - MS-PS4-1: Wave Energy & Amplitude
        - MS-PS4-2: Wave Interactions
        """)
    
    st.markdown("""
    ### 🚀 Getting Started:
    1. **Study Notes**: Review key concepts and scientific principles
    2. **Simulations**: Interact with physics phenomena through visualizations
    3. **Practice Quiz**: Test your understanding with 5 questions per standard
    4. **Quiz Results**: Track your progress and identify areas for improvement
    
    Use the sidebar to navigate between sections. Good luck learning! 📖✨
    """)

def show_study_notes():
    st.markdown('<h2 class="standard-header">📖 Study Notes</h2>', unsafe_allow_html=True)
    
    # Standard selection
    standard = st.selectbox(
        "Select a standard to study:",
        list(STUDY_NOTES.keys()),
        format_func=lambda x: f"{x}: {STUDY_NOTES[x]['title']}"
    )
    
    if standard:
        note = STUDY_NOTES[standard]
        st.markdown(f'<h3 class="standard-header">{standard}: {note["title"]}</h3>', unsafe_allow_html=True)
        st.markdown(f'<div class="concept-box">{note["content"]}</div>', unsafe_allow_html=True)

def show_simulations():
    st.markdown('<h2 class="standard-header">🧪 Interactive Simulations</h2>', unsafe_allow_html=True)
    
    # Simulation selection
    sim_choice = st.selectbox(
        "Choose a simulation:",
        [
            "Newton's Third Law - Collision",
            "Force and Acceleration",
            "Electric Forces",
            "Gravitational Forces", 
            "Kinetic Energy vs Mass/Speed",
            "Potential Energy",
            "Wave Properties",
            "Wave Interactions"
        ]
    )
    
    if sim_choice == "Newton's Third Law - Collision":
        collision_simulation()
    elif sim_choice == "Force and Acceleration":
        force_acceleration_simulation()
    elif sim_choice == "Electric Forces":
        electric_forces_simulation()
    elif sim_choice == "Gravitational Forces":
        gravitational_simulation()
    elif sim_choice == "Kinetic Energy vs Mass/Speed":
        kinetic_energy_simulation()
    elif sim_choice == "Potential Energy":
        potential_energy_simulation()
    elif sim_choice == "Wave Properties":
        wave_properties_simulation()
    elif sim_choice == "Wave Interactions":
        wave_interactions_simulation()

def collision_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### 🚗 Newton's Third Law: Collision Simulation")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Parameters:**")
        mass1 = st.slider("Mass of Object 1 (kg)", 1, 10, 5)
        mass2 = st.slider("Mass of Object 2 (kg)", 1, 10, 3)
        velocity1 = st.slider("Initial Velocity 1 (m/s)", 0, 10, 8)
        velocity2 = st.slider("Initial Velocity 2 (m/s)", -5, 5, -2)
    
    with col2:
        # Calculate collision results using conservation laws
        # Conservation of momentum: m1*v1 + m2*v2 = m1*v1f + m2*v2f
        # Conservation of energy (elastic): ½m1*v1² + ½m2*v2² = ½m1*v1f² + ½m2*v2f²
        
        # For elastic collision:
        v1f = ((mass1 - mass2) * velocity1 + 2 * mass2 * velocity2) / (mass1 + mass2)
        v2f = ((mass2 - mass1) * velocity2 + 2 * mass1 * velocity1) / (mass1 + mass2)
        
        # Calculate forces (equal and opposite)
        # F = Δp/Δt, assuming collision time of 0.1 seconds
        collision_time = 0.1
        force1 = mass1 * (v1f - velocity1) / collision_time
        force2 = mass2 * (v2f - velocity2) / collision_time
        
        # Create visualization
        fig = go.Figure()
        
        # Before collision
        fig.add_trace(go.Scatter(
            x=[2, 8], y=[2, 2], mode='markers+text',
            marker=dict(size=[mass1*10, mass2*10], color=['blue', 'red']),
            text=[f'M1={mass1}kg<br>v={velocity1}m/s', f'M2={mass2}kg<br>v={velocity2}m/s'],
            textposition="top center", name="Before"
        ))
        
        # After collision  
        fig.add_trace(go.Scatter(
            x=[2, 8], y=[1, 1], mode='markers+text',
            marker=dict(size=[mass1*10, mass2*10], color=['lightblue', 'lightcoral']),
            text=[f'v={v1f:.1f}m/s', f'v={v2f:.1f}m/s'],
            textposition="top center", name="After"
        ))
        
        fig.update_layout(
            title="Collision Analysis",
            xaxis_title="Position", yaxis_title="",
            showlegend=True, height=400,
            yaxis=dict(range=[0, 3])
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Show calculations
        st.markdown(f"""
        **Results:**
        - Final velocity 1: {v1f:.2f} m/s
        - Final velocity 2: {v2f:.2f} m/s
        - Force on object 1: {force1:.1f} N
        - Force on object 2: {force2:.1f} N
        - **Newton's 3rd Law**: Forces are equal and opposite! ({abs(force1):.1f} N)
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def force_acceleration_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### ⚡ Force and Acceleration (F = ma)")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Parameters:**")
        force = st.slider("Applied Force (N)", 0, 50, 20)
        mass = st.slider("Object Mass (kg)", 1, 20, 5)
        friction = st.slider("Friction Force (N)", 0, 20, 2)
    
    with col2:
        # Calculate net force and acceleration
        net_force = force - friction
        acceleration = net_force / mass if mass > 0 else 0
        
        # Create force diagram
        fig = make_subplots(rows=2, cols=1, 
                           subplot_titles=['Force Diagram', 'Acceleration vs Time'])
        
        # Force vectors
        fig.add_trace(go.Scatter(
            x=[0, force/10], y=[0, 0], mode='lines+markers',
            line=dict(color='green', width=8), name='Applied Force',
            marker=dict(size=10)
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=[0, -friction/10], y=[0.5, 0.5], mode='lines+markers',
            line=dict(color='red', width=8), name='Friction',
            marker=dict(size=10)
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=[0, net_force/10], y=[1, 1], mode='lines+markers',
            line=dict(color='blue', width=8), name='Net Force',
            marker=dict(size=10)
        ), row=1, col=1)
        
        # Acceleration graph
        time = np.linspace(0, 5, 100)
        velocity = acceleration * time
        fig.add_trace(go.Scatter(
            x=time, y=velocity, mode='lines',
            line=dict(color='purple', width=3), name='Velocity'
        ), row=2, col=1)
        
        fig.update_layout(height=600, showlegend=True)
        fig.update_xaxes(title_text="Force Scale", row=1, col=1)
        fig.update_xaxes(title_text="Time (s)", row=2, col=1)
        fig.update_yaxes(title_text="Force Level", row=1, col=1)
        fig.update_yaxes(title_text="Velocity (m/s)", row=2, col=1)
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"""
        **Calculations:**
        - Applied Force: {force} N
        - Friction Force: {friction} N  
        - **Net Force**: {net_force} N
        - **Acceleration**: {acceleration:.2f} m/s²
        - **Relationship**: F = ma → a = F/m
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def electric_forces_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### ⚡ Electric Forces Between Charges")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Parameters:**")
        charge1 = st.slider("Charge 1 (μC)", -10, 10, 5)
        charge2 = st.slider("Charge 2 (μC)", -10, 10, -3)
        distance = st.slider("Distance (cm)", 1, 20, 10)
    
    with col2:
        # Calculate electric force using Coulomb's law
        # F = k * |q1 * q2| / r²
        k = 8.99e9  # Coulomb's constant
        q1 = charge1 * 1e-6  # Convert to Coulomb
        q2 = charge2 * 1e-6
        r = distance * 0.01  # Convert to meters
        
        force_magnitude = k * abs(q1 * q2) / (r**2)
        
        # Determine if attractive or repulsive
        if (charge1 > 0 and charge2 > 0) or (charge1 < 0 and charge2 < 0):
            force_type = "Repulsive"
            force_direction = "←  →"
        else:
            force_type = "Attractive" 
            force_direction = "→  ←"
        
        # Create visualization
        fig = go.Figure()
        
        # Charges
        fig.add_trace(go.Scatter(
            x=[2, 2 + distance/2], y=[0, 0], mode='markers+text',
            marker=dict(
                size=40, 
                color=['red' if charge1 > 0 else 'blue', 
                       'red' if charge2 > 0 else 'blue']
            ),
            text=[f'{charge1:+}μC', f'{charge2:+}μC'],
            textposition="top center", name="Charges"
        ))
        
        # Force arrows
        if force_type == "Repulsive":
            # Arrows pointing away from each other
            fig.add_annotation(x=2-0.5, y=0, ax=2, ay=0, 
                             arrowhead=2, arrowsize=2, arrowcolor="orange")
            fig.add_annotation(x=2+distance/2+0.5, y=0, ax=2+distance/2, ay=0,
                             arrowhead=2, arrowsize=2, arrowcolor="orange")
        else:
            # Arrows pointing toward each other
            fig.add_annotation(x=2+0.5, y=0, ax=2, ay=0,
                             arrowhead=2, arrowsize=2, arrowcolor="green")
            fig.add_annotation(x=2+distance/2-0.5, y=0, ax=2+distance/2, ay=0,
                             arrowhead=2, arrowsize=2, arrowcolor="green")
        
        fig.update_layout(
            title=f"Electric Force: {force_type}",
            xaxis_title="Position", yaxis_title="",
            height=300, showlegend=False,
            xaxis=dict(range=[0, 15]), yaxis=dict(range=[-2, 2])
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Force vs distance graph
        distances = np.linspace(1, 20, 100)
        forces = [k * abs(q1 * q2) / ((d * 0.01)**2) for d in distances]
        
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=distances, y=forces, mode='lines',
                                 line=dict(color='purple', width=3)))
        fig2.update_layout(
            title="Force vs Distance (Inverse Square Law)",
            xaxis_title="Distance (cm)", yaxis_title="Force (N)",
            height=300
        )
        
        st.plotly_chart(fig2, use_container_width=True)
        
        st.markdown(f"""
        **Results:**
        - **Force Magnitude**: {force_magnitude:.2e} N
        - **Force Type**: {force_type} {force_direction}
        - **Key Principle**: Like charges repel, unlike charges attract
        - **Distance Effect**: Force ∝ 1/r² (inverse square law)
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def gravitational_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### 🌍 Gravitational Forces")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Parameters:**")
        mass1 = st.slider("Mass 1 (kg)", 1, 100, 50)
        mass2 = st.slider("Mass 2 (kg)", 1, 100, 25)
        distance = st.slider("Distance (m)", 1, 20, 10)
    
    with col2:
        # Calculate gravitational force
        G = 6.67e-11  # Gravitational constant
        force = G * mass1 * mass2 / (distance**2)
        
        # Create visualization
        fig = go.Figure()
        
        # Masses (size proportional to mass)
        fig.add_trace(go.Scatter(
            x=[2, 2 + distance/2], y=[0, 0], mode='markers+text',
            marker=dict(size=[mass1/2 + 10, mass2/2 + 10], color=['brown', 'gray']),
            text=[f'M1={mass1}kg', f'M2={mass2}kg'],
            textposition="top center", name="Masses"
        ))
        
        # Attraction arrows (always toward each other for gravity)
        fig.add_annotation(x=2+0.8, y=0, ax=2, ay=0,
                         arrowhead=2, arrowsize=2, arrowcolor="red")
        fig.add_annotation(x=2+distance/2-0.8, y=0, ax=2+distance/2, ay=0,
                         arrowhead=2, arrowsize=2, arrowcolor="red")
        
        fig.update_layout(
            title="Gravitational Attraction (Always Attractive)",
            xaxis_title="Position", yaxis_title="",
            height=300, showlegend=False,
            xaxis=dict(range=[0, 25]), yaxis=dict(range=[-2, 2])
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Force vs distance and mass graphs
        fig2 = make_subplots(rows=1, cols=2, 
                            subplot_titles=['Force vs Distance', 'Force vs Mass'])
        
        # Force vs distance
        distances = np.linspace(1, 20, 100)
        forces_dist = [G * mass1 * mass2 / d**2 for d in distances]
        fig2.add_trace(go.Scatter(x=distances, y=forces_dist, mode='lines',
                                 line=dict(color='blue', width=3)), row=1, col=1)
        
        # Force vs mass (keeping other mass and distance constant)
        masses = np.linspace(1, 100, 100)
        forces_mass = [G * m * mass2 / distance**2 for m in masses]
        fig2.add_trace(go.Scatter(x=masses, y=forces_mass, mode='lines',
                                 line=dict(color='green', width=3)), row=1, col=2)
        
        fig2.update_xaxes(title_text="Distance (m)", row=1, col=1)
        fig2.update_xaxes(title_text="Mass 1 (kg)", row=1, col=2)
        fig2.update_yaxes(title_text="Force (N)", row=1, col=1)
        fig2.update_yaxes(title_text="Force (N)", row=1, col=2)
        fig2.update_layout(height=400, showlegend=False)
        
        st.plotly_chart(fig2, use_container_width=True)
        
        st.markdown(f"""
        **Results:**
        - **Gravitational Force**: {force:.2e} N
        - **Direction**: Always attractive (masses pull toward each other)
        - **Distance Effect**: F ∝ 1/r² (inverse square law)
        - **Mass Effect**: F ∝ m₁ × m₂ (directly proportional)
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def kinetic_energy_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### 🏃 Kinetic Energy Relationships")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Parameters:**")
        mass = st.slider("Mass (kg)", 1, 20, 10)
        velocity = st.slider("Velocity (m/s)", 1, 15, 8)
    
    with col2:
        # Calculate kinetic energy
        kinetic_energy = 0.5 * mass * velocity**2
        
        # Create comparison graphs
        fig = make_subplots(rows=2, cols=2,
                           subplot_titles=['KE vs Mass (constant v)', 'KE vs Velocity (constant m)',
                                         'Current Object', 'Energy Bar Chart'])
        
        # KE vs mass (constant velocity)
        masses = np.linspace(1, 20, 100)
        ke_mass = [0.5 * m * velocity**2 for m in masses]
        fig.add_trace(go.Scatter(x=masses, y=ke_mass, mode='lines',
                                line=dict(color='blue', width=3)), row=1, col=1)
        fig.add_trace(go.Scatter(x=[mass], y=[kinetic_energy], mode='markers',
                                marker=dict(size=15, color='red')), row=1, col=1)
        
        # KE vs velocity (constant mass)
        velocities = np.linspace(1, 15, 100)
        ke_vel = [0.5 * mass * v**2 for v in velocities]
        fig.add_trace(go.Scatter(x=velocities, y=ke_vel, mode='lines',
                                line=dict(color='green', width=3)), row=1, col=2)
        fig.add_trace(go.Scatter(x=[velocity], y=[kinetic_energy], mode='markers',
                                marker=dict(size=15, color='red')), row=1, col=2)
        
        # Current object visualization
        fig.add_trace(go.Scatter(x=[5], y=[0], mode='markers+text',
                                marker=dict(size=mass*3, color='orange'),
                                text=f'Mass: {mass}kg<br>Velocity: {velocity}m/s<br>KE: {kinetic_energy:.1f}J',
                                textposition="top center"), row=2, col=1)
        
        # Energy comparison bar chart
        comparison_scenarios = ['Half mass', 'Current', 'Double mass', 'Double velocity']
        comparison_energies = [
            0.5 * (mass/2) * velocity**2,  # Half mass
            kinetic_energy,  # Current
            0.5 * (mass*2) * velocity**2,  # Double mass
            0.5 * mass * (velocity*2)**2   # Double velocity
        ]
        
        fig.add_trace(go.Bar(x=comparison_scenarios, y=comparison_energies,
                            marker_color=['lightblue', 'orange', 'lightgreen', 'red']), 
                     row=2, col=2)
        
        fig.update_xaxes(title_text="Mass (kg)", row=1, col=1)
        fig.update_xaxes(title_text="Velocity (m/s)", row=1, col=2)
        fig.update_xaxes(title_text="Position", row=2, col=1)
        fig.update_xaxes(title_text="Scenario", row=2, col=2)
        fig.update_yaxes(title_text="KE (J)", row=1, col=1)
        fig.update_yaxes(title_text="KE (J)", row=1, col=2)
        fig.update_yaxes(title_text="", row=2, col=1)
        fig.update_yaxes(title_text="KE (J)", row=2, col=2)
        
        fig.update_layout(height=600, showlegend=False)
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"""
        **Results:**
        - **Current Kinetic Energy**: {kinetic_energy:.1f} J
        - **Formula**: KE = ½mv²
        - **Mass Effect**: Linear relationship (KE ∝ m)
        - **Velocity Effect**: Quadratic relationship (KE ∝ v²)
        - **Key Insight**: Doubling velocity quadruples energy!
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def potential_energy_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### ⛰️ Potential Energy Systems")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Parameters:**")
        mass = st.slider("Object Mass (kg)", 1, 10, 5)
        height = st.slider("Height (m)", 0, 20, 10)
        spring_compression = st.slider("Spring Compression (m)", 0, 2, 0.5)
        spring_constant = st.slider("Spring Constant (N/m)", 10, 100, 50)
    
    with col2:
        # Calculate potential energies
        g = 9.8  # gravity
        gravitational_pe = mass * g * height
        elastic_pe = 0.5 * spring_constant * spring_compression**2
        total_pe = gravitational_pe + elastic_pe
        
        # Create visualization
        fig = make_subplots(rows=2, cols=2,
                           subplot_titles=['Gravitational PE Setup', 'Spring PE Setup',
                                         'PE vs Height', 'PE vs Compression'])
        
        # Gravitational PE visualization
        fig.add_trace(go.Scatter(x=[0, 0], y=[0, height], mode='lines',
                                line=dict(color='brown', width=5)), row=1, col=1)
        fig.add_trace(go.Scatter(x=[0], y=[height], mode='markers+text',
                                marker=dict(size=mass*5, color='red'),
                                text=f'{mass}kg<br>h={height}m', textposition="right"), row=1, col=1)
        fig.add_trace(go.Scatter(x=[-0.5, 0.5], y=[0, 0], mode='lines',
                                line=dict(color='black', width=8)), row=1, col=1)
        
        # Spring PE visualization  
        spring_x = np.linspace(0, spring_compression, 20)
        spring_y = 0.2 * np.sin(20 * spring_x)  # Zigzag pattern for spring
        fig.add_trace(go.Scatter(x=spring_x, y=spring_y, mode='lines',
                                line=dict(color='blue', width=3)), row=1, col=2)
        fig.add_trace(go.Scatter(x=[spring_compression], y=[0], mode='markers+text',
                                marker=dict(size=20, color='orange'),
                                text=f'Compressed<br>{spring_compression}m', textposition="top"), row=1, col=2)
        
        # PE vs height graph
        heights = np.linspace(0, 20, 100)
        gpe_values = [mass * g * h for h in heights]
        fig.add_trace(go.Scatter(x=heights, y=gpe_values, mode='lines',
                                line=dict(color='green', width=3)), row=2, col=1)
        fig.add_trace(go.Scatter(x=[height], y=[gravitational_pe], mode='markers',
                                marker=dict(size=15, color='red')), row=2, col=1)
        
        # PE vs compression graph
        compressions = np.linspace(0, 2, 100)
        epe_values = [0.5 * spring_constant * x**2 for x in compressions]
        fig.add_trace(go.Scatter(x=compressions, y=epe_values, mode='lines',
                                line=dict(color='purple', width=3)), row=2, col=2)
        fig.add_trace(go.Scatter(x=[spring_compression], y=[elastic_pe], mode='markers',
                                marker=dict(size=15, color='orange')), row=2, col=2)
        
        fig.update_xaxes(title_text="Position", row=1, col=1)
        fig.update_xaxes(title_text="Compression", row=1, col=2)
        fig.update_xaxes(title_text="Height (m)", row=2, col=1)
        fig.update_xaxes(title_text="Compression (m)", row=2, col=2)
        fig.update_yaxes(title_text="Height", row=1, col=1)
        fig.update_yaxes(title_text="", row=1, col=2)
        fig.update_yaxes(title_text="GPE (J)", row=2, col=1)
        fig.update_yaxes(title_text="EPE (J)", row=2, col=2)
        
        fig.update_layout(height=600, showlegend=False)
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Energy summary
        st.markdown(f"""
        **Energy Summary:**
        - **Gravitational PE**: {gravitational_pe:.1f} J (PE = mgh)
        - **Elastic PE**: {elastic_pe:.1f} J (PE = ½kx²)
        - **Total PE**: {total_pe:.1f} J
        
        **Key Concepts:**
        - Higher objects have more gravitational PE
        - More compressed/stretched springs have more elastic PE
        - PE can convert to KE when objects move
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def wave_properties_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### 🌊 Wave Properties and Energy")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Adjust Wave Parameters:**")
        amplitude = st.slider("Amplitude", 0.5, 5, 2)
        frequency = st.slider("Frequency (Hz)", 0.5, 3, 1.5)
        wave_speed = st.slider("Wave Speed (m/s)", 1, 10, 5)
    
    with col2:
        # Calculate wave properties
        wavelength = wave_speed / frequency
        period = 1 / frequency
        energy_ratio = amplitude**2  # Energy proportional to amplitude squared
        
        # Create wave visualization
        x = np.linspace(0, 4*wavelength, 1000)
        y = amplitude * np.sin(2 * np.pi * x / wavelength)
        
        fig = make_subplots(rows=2, cols=2,
                           subplot_titles=['Wave Pattern', 'Energy vs Amplitude',
                                         'Wave Properties', 'Amplitude Comparison'])
        
        # Main wave plot
        fig.add_trace(go.Scatter(x=x, y=y, mode='lines',
                                line=dict(color='blue', width=3), name='Wave'), row=1, col=1)
        fig.add_hline(y=0, line_dash="dash", line_color="black", row=1, col=1)
        fig.add_hline(y=amplitude, line_dash="dot", line_color="red", row=1, col=1)
        fig.add_hline(y=-amplitude, line_dash="dot", line_color="red", row=1, col=1)
        
        # Energy vs amplitude (E ∝ A²)
        amplitudes = np.linspace(0.5, 5, 100)
        energies = amplitudes**2
        fig.add_trace(go.Scatter(x=amplitudes, y=energies, mode='lines',
                                line=dict(color='red', width=3)), row=1, col=2)
        fig.add_trace(go.Scatter(x=[amplitude], y=[energy_ratio], mode='markers',
                                marker=dict(size=15, color='orange')), row=1, col=2)
        
        # Wave properties table
        properties_text = f"""
        Amplitude: {amplitude:.1f} units<br>
        Frequency: {frequency:.1f} Hz<br>
        Wavelength: {wavelength:.1f} m<br>
        Period: {period:.2f} s<br>
        Speed: {wave_speed} m/s<br>
        Energy ∝ A²: {energy_ratio:.1f}
        """
        fig.add_annotation(x=0.5, y=0.5, text=properties_text, 
                          xref="x domain", yref="y domain",
                          showarrow=False, font=dict(size=12), row=2, col=1)
        
        # Amplitude comparison
        x_comp = np.linspace(0, 2*wavelength, 500)
        y1 = 1 * np.sin(2 * np.pi * x_comp / wavelength)  # Small amplitude
        y2 = 3 * np.sin(2 * np.pi * x_comp / wavelength)  # Large amplitude
        
        fig.add_trace(go.Scatter(x=x_comp, y=y1, mode='lines',
                                line=dict(color='lightblue', width=2), name='Low Energy'), row=2, col=2)
        fig.add_trace(go.Scatter(x=x_comp, y=y2, mode='lines',
                                line=dict(color='darkblue', width=3), name='High Energy'), row=2, col=2)
        
        fig.update_xaxes(title_text="Position (m)", row=1, col=1)
        fig.update_xaxes(title_text="Amplitude", row=1, col=2)
        fig.update_xaxes(title_text="", row=2, col=1)
        fig.update_xaxes(title_text="Position (m)", row=2, col=2)
        fig.update_yaxes(title_text="Displacement", row=1, col=1)
        fig.update_yaxes(title_text="Energy (A²)", row=1, col=2)
        fig.update_yaxes(title_text="", row=2, col=1)
        fig.update_yaxes(title_text="Displacement", row=2, col=2)
        
        fig.update_layout(height=600, showlegend=True)
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"""
        **Wave Analysis:**
        - **Wavelength**: {wavelength:.1f} m (distance between peaks)
        - **Period**: {period:.2f} s (time for one complete wave)
        - **Energy Relationship**: E ∝ A² = {energy_ratio:.1f}
        - **Key Insight**: Doubling amplitude quadruples energy!
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def wave_interactions_simulation():
    st.markdown('<div class="simulation-box">', unsafe_allow_html=True)
    st.markdown("### 🔄 Wave Interactions with Materials")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("**Choose Interaction:**")
        interaction = st.selectbox("Wave Behavior", 
                                 ["Reflection", "Absorption", "Transmission"])
        
        material = st.selectbox("Material Type",
                               ["Mirror (Reflective)", "Black Surface (Absorptive)", 
                                "Glass (Transmissive)", "Rough Surface"])
        
        wave_intensity = st.slider("Incident Wave Intensity", 1, 10, 7)
    
    with col2:
        # Calculate interaction percentages based on material
        if "Mirror" in material:
            reflected, absorbed, transmitted = 90, 5, 5
        elif "Black" in material:
            reflected, absorbed, transmitted = 5, 90, 5
        elif "Glass" in material:
            reflected, absorbed, transmitted = 10, 10, 80
        else:  # Rough surface
            reflected, absorbed, transmitted = 30, 60, 10
        
        # Calculate actual intensities
        reflected_intensity = wave_intensity * reflected / 100
        absorbed_intensity = wave_intensity * absorbed / 100
        transmitted_intensity = wave_intensity * transmitted / 100
        
        # Create visualization
        fig = make_subplots(rows=2, cols=2,
                           subplot_titles=['Wave Interaction Diagram', 'Intensity Distribution',
                                         'Material Properties', 'Wave Behavior Examples'])
        
        # Wave interaction diagram
        # Incident wave
        fig.add_trace(go.Scatter(x=[0, 5], y=[2, 2], mode='lines+markers',
                                line=dict(color='blue', width=5), 
                                marker=dict(size=10, symbol='arrow-right'),
                                name='Incident'), row=1, col=1)
        
        # Material boundary
        fig.add_trace(go.Scatter(x=[5, 5], y=[0, 4], mode='lines',
                                line=dict(color='black', width=8)), row=1, col=1)
        
        # Reflected wave (if significant)
        if reflected > 20:
            fig.add_trace(go.Scatter(x=[5, 0], y=[2.5, 2.5], mode='lines+markers',
                                    line=dict(color='red', width=3),
                                    marker=dict(size=8, symbol='arrow-left'),
                                    name='Reflected'), row=1, col=1)
        
        # Transmitted wave (if significant)
        if transmitted > 20:
            fig.add_trace(go.Scatter(x=[5, 10], y=[1.5, 1.5], mode='lines+markers',
                                    line=dict(color='green', width=3),
                                    marker=dict(size=8, symbol='arrow-right'),
                                    name='Transmitted'), row=1, col=1)
        
        # Intensity bar chart
        behaviors = ['Reflected', 'Absorbed', 'Transmitted']
        intensities = [reflected_intensity, absorbed_intensity, transmitted_intensity]
        colors = ['red', 'orange', 'green']
        
        fig.add_trace(go.Bar(x=behaviors, y=intensities, 
                            marker_color=colors, text=[f'{i:.1f}' for i in intensities],
                            textposition='auto'), row=1, col=2)
        
        # Material properties text
        properties_text = f"""
        Material: {material}<br><br>
        Reflection: {reflected}%<br>
        Absorption: {absorbed}%<br>
        Transmission: {transmitted}%<br><br>
        Total: {reflected + absorbed + transmitted}%
        """
        fig.add_annotation(x=0.5, y=0.5, text=properties_text,
                          xref="x domain", yref="y domain",
                          showarrow=False, font=dict(size=12),
                          bgcolor="lightgray", bordercolor="black", row=2, col=1)
        
        # Examples of wave behaviors
        examples = {
            "Reflection": ["Mirrors", "Echoes", "Radar"],
            "Absorption": ["Black paint", "Sound foam", "Dark clothing"],
            "Transmission": ["Windows", "Air", "Clear water"]
        }
        
        example_text = ""
        for behavior, items in examples.items():
            example_text += f"<b>{behavior}:</b><br>"
            for item in items:
                example_text += f"• {item}<br>"
            example_text += "<br>"
        
        fig.add_annotation(x=0.5, y=0.5, text=example_text,
                          xref="x domain", yref="y domain",
                          showarrow=False, font=dict(size=10),
                          bgcolor="lightyellow"), row=2, col=2)
        
        fig.update_xaxes(title_text="Position", row=1, col=1)
        fig.update_xaxes(title_text="Wave Behavior", row=1, col=2)
        fig.update_yaxes(title_text="Height", row=1, col=1)
        fig.update_yaxes(title_text="Intensity", row=1, col=2)
        
        # Hide axes for text boxes
        fig.update_xaxes(showticklabels=False, row=2, col=1)
        fig.update_yaxes(showticklabels=False, row=2, col=1)
        fig.update_xaxes(showticklabels=False, row=2, col=2)
        fig.update_yaxes(showticklabels=False, row=2, col=2)
        
        fig.update_layout(height=600, showlegend=True)
        
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"""
        **Interaction Results:**
        - **Incident Intensity**: {wave_intensity:.1f} units
        - **Reflected**: {reflected_intensity:.1f} units ({reflected}%)
        - **Absorbed**: {absorbed_intensity:.1f} units ({absorbed}%)  
        - **Transmitted**: {transmitted_intensity:.1f} units ({transmitted}%)
        
        **Key Principle**: Energy is conserved - all incident energy is accounted for!
        """)
    
    st.markdown('</div>', unsafe_allow_html=True)

def show_quiz():
    st.markdown('<h2 class="standard-header">📝 Practice Quiz</h2>', unsafe_allow_html=True)
    
    # Standard selection
    standard = st.selectbox(
        "Select standard to quiz:",
        list(QUIZ_DATA.keys()),
        format_func=lambda x: f"{x}: {STUDY_NOTES[x]['title']}"
    )
    
    if standard and standard in QUIZ_DATA:
        st.markdown(f'<h3 class="standard-header">Quiz: {STUDY_NOTES[standard]["title"]}</h3>', unsafe_allow_html=True)
        
        questions = QUIZ_DATA[standard]["questions"]
        user_answers = []
        
        # Display all questions
        for i, question_data in enumerate(questions):
            st.markdown(f'<div class="question-box">', unsafe_allow_html=True)
            st.markdown(f"**Question {i+1}:** {question_data['q']}")
            
            # Create unique key for each question
            key = f"{standard}_q{i}"
            
            answer = st.radio(
                "Choose your answer:",
                question_data["options"],
                key=key,
                index=None
            )
            
            user_answers.append(answer)
            st.markdown('</div>', unsafe_allow_html=True)
        
        # Submit quiz button
        if st.button("Submit Quiz", key=f"submit_{standard}"):
            score = 0
            results = []
            
            for i, (question_data, user_answer) in enumerate(zip(questions, user_answers)):
                is_correct = False
                if user_answer is not None:
                    user_answer_index = question_data["options"].index(user_answer)
                    is_correct = user_answer_index == question_data["correct"]
                    if is_correct:
                        score += 1
                
                results.append({
                    'question': i + 1,
                    'user_answer': user_answer,
                    'correct_answer': question_data["options"][question_data["correct"]],
                    'is_correct': is_correct,
                    'explanation': question_data["explanation"]
                })
            
            # Store results in session state
            st.session_state.quiz_scores[standard] = {
                'score': score,
                'total': len(questions),
                'percentage': (score / len(questions)) * 100,
                'results': results
            }
            
            # Display immediate results
            st.markdown("---")
            st.markdown(f'<h3 class="standard-header">Quiz Results</h3>', unsafe_allow_html=True)
            
            percentage = (score / len(questions)) * 100
            st.metric("Your Score", f"{score}/{len(questions)}", f"{percentage:.1f}%")
            
            # Show detailed results
            for i, result in enumerate(results):
                if result['user_answer'] is None:
                    st.markdown(f'<div class="answer-incorrect">Question {i+1}: No answer provided</div>', unsafe_allow_html=True)
                elif result['is_correct']:
                    st.markdown(f'<div class="answer-correct">✅ Question {i+1}: Correct!</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="answer-incorrect">❌ Question {i+1}: Incorrect</div>', unsafe_allow_html=True)
                    st.markdown(f"**Your answer:** {result['user_answer']}")
                    st.markdown(f"**Correct answer:** {result['correct_answer']}")
                
                st.markdown(f"**Explanation:** {result['explanation']}")
                st.markdown("---")

def show_quiz_results():
    st.markdown('<h2 class="standard-header">📊 Quiz Results Summary</h2>', unsafe_allow_html=True)
    
    if not st.session_state.quiz_scores:
        st.info("No quiz results available yet. Take some quizzes to see your progress!")
        return
    
    # Overall summary
    total_quizzes = len(st.session_state.quiz_scores)
    total_questions = sum(result['total'] for result in st.session_state.quiz_scores.values())
    total_correct = sum(result['score'] for result in st.session_state.quiz_scores.values())
    overall_percentage = (total_correct / total_questions) * 100 if total_questions > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Quizzes Taken", total_quizzes)
    with col2:
        st.metric("Total Questions", total_questions)
    with col3:
        st.metric("Correct Answers", total_correct)
    with col4:
        st.metric("Overall Score", f"{overall_percentage:.1f}%")
    
    # Detailed results by standard
    st.markdown("### 📋 Results by Standard")
    
    # Create results dataframe
    results_data = []
    for standard, result in st.session_state.quiz_scores.items():
        results_data.append({
            'Standard': standard,
            'Title': STUDY_NOTES[standard]['title'],
            'Score': f"{result['score']}/{result['total']}",
            'Percentage': f"{result['percentage']:.1f}%"
        })
    
    if results_data:
        df = pd.DataFrame(results_data)
        st.dataframe(df, use_container_width=True)
        
        # Performance visualization
        fig = go.Figure(data=go.Bar(
            x=[row['Standard'] for row in results_data],
            y=[st.session_state.quiz_scores[row['Standard']]['percentage'] for row in results_data],
            marker_color=['green' if st.session_state.quiz_scores[row['Standard']]['percentage'] >= 80 
                         else 'orange' if st.session_state.quiz_scores[row['Standard']]['percentage'] >= 60 
                         else 'red' for row in results_data]
        ))
        
        fig.update_layout(
            title="Quiz Performance by Standard",
            xaxis_title="Standard",
            yaxis_title="Percentage (%)",
            yaxis=dict(range=[0, 100])
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Performance analysis
        st.markdown("### 🎯 Performance Analysis")
        
        excellent = [standard for standard, result in st.session_state.quiz_scores.items() 
                    if result['percentage'] >= 90]
        good = [standard for standard, result in st.session_state.quiz_scores.items() 
               if 70 <= result['percentage'] < 90]
        needs_work = [standard for standard, result in st.session_state.quiz_scores.items() 
                     if result['percentage'] < 70]
        
        if excellent:
            st.success(f"🌟 **Excellent mastery** (≥90%): {', '.join(excellent)}")
        
        if good:
            st.info(f"👍 **Good understanding** (70-89%): {', '.join(good)}")
        
        if needs_work:
            st.warning(f"📚 **Needs more study** (<70%): {', '.join(needs_work)}")
            st.markdown("**Recommendation:** Review the study notes and try the simulations for these standards.")
    
    # Clear results option
    if st.button("🔄 Clear All Results"):
        st.session_state.quiz_scores = {}
        st.success("All quiz results have been cleared!")
        st.rerun()

if __name__ == "__main__":
    main()