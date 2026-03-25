import streamlit as st
import random
import base64

# --- CSS STYLING (The Unified Arcade Grid) ---
st.markdown("""
    <style>
    /* 1. Scoreboard styling */
    [data-testid="metric-container"] {
        background-color: #111;
        border: 2px solid #333;
        border-radius: 10px;
        padding: 10px;
        text-align: center;
        box-shadow: 0 0 15px rgba(76, 175, 80, 0.2);
    }
    
    /* 2. The Game Board Grid */
    /* We give every button a solid background and a neon border */
    .stButton > button {
        width: 100%;
        height: 120px;
        font-size: 60px;
        font-weight: bold;
        background-color: #121212 !important;
        border: 2px solid #4CAF50 !important; 
        color: white !important;
        border-radius: 0px !important; /* Sharp corners so they connect perfectly */
        transition: 0.2s;
    }
    
    /* Inner glow effect when you hover your mouse */
    .stButton > button:hover {
        background-color: #1e1e1e !important;
        box-shadow: inset 0 0 20px rgba(76, 175, 80, 0.5);
    }
    
    /* 3. Snap the boxes together by removing Streamlit's default gaps */
    [data-testid="column"] {
        padding: 0 !important;
    }
    [data-testid="stHorizontalBlock"] {
        gap: 0rem !important;
    }
    </style>
""", unsafe_allow_html=True)

# --- AUDIO HELPER ---
def play_sound(file_path):
    try:
        with open(file_path, "rb") as f:
            data = f.read()
            b64 = base64.b64encode(data).decode()
            md = f'<audio autoplay="true" style="display:none;"><source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>'
            st.markdown(md, unsafe_allow_html=True)
    except FileNotFoundError:
        pass

st.title("Tic-Tac-Toe ❌⭕")

# --- 1. MEMORY (SESSION STATE) ---
if 'board' not in st.session_state:
    st.session_state.board = [None] * 9  
if 'player_symbol' not in st.session_state:
    st.session_state.player_symbol = None
if 'comp_symbol' not in st.session_state:
    st.session_state.comp_symbol = None
if 'winner' not in st.session_state:
    st.session_state.winner = None
if 'sound_played' not in st.session_state:
    st.session_state.sound_played = False
if 'player_score' not in st.session_state:
    st.session_state.player_score = 0
if 'comp_score' not in st.session_state:
    st.session_state.comp_score = 0
if 'ties' not in st.session_state:
    st.session_state.ties = 0
if 'score_tallied' not in st.session_state:
    st.session_state.score_tallied = False

# --- 2. THE SCOREBOARD ---
score_col1, score_col2, score_col3 = st.columns(3)
score_col1.metric("PLAYER", st.session_state.player_score)
score_col2.metric("TIES", st.session_state.ties)
score_col3.metric("ROBOT", st.session_state.comp_score)
st.divider()

# --- 3. THE CORE LOGIC ---
def check_win(board):
    win_paths = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
    for a, b, c in win_paths:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a] 
    if None not in board:
        return "Tie"
    return None

def computer_turn():
    empty_spots = [i for i, spot in enumerate(st.session_state.board) if spot is None]
    if empty_spots and st.session_state.winner is None:
        choice = random.choice(empty_spots)
        st.session_state.board[choice] = st.session_state.comp_symbol

def reset_game():
    st.session_state.board = [None] * 9
    st.session_state.winner = None
    st.session_state.sound_played = False
    st.session_state.score_tallied = False 

# --- 4. THE INTERFACE ---
if st.session_state.player_symbol is None:
    st.subheader("Choose your weapon:")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Play as ❌", use_container_width=True):
            st.session_state.player_symbol = "❌"
            st.session_state.comp_symbol = "⭕"
            st.rerun() 
    with col2:
        if st.button("Play as ⭕", use_container_width=True):
            st.session_state.player_symbol = "⭕"
            st.session_state.comp_symbol = "❌"
            st.rerun()

else:
    # Build the Unified Grid
    for row in range(3):
        cols = st.columns([1,1,1]) 
        for col in range(3):
            index = row * 3 + col 
            label = st.session_state.board[index] if st.session_state.board[index] else " "
            
            with cols[col]:
                # use_container_width=True is crucial here so the buttons expand and touch
                if st.button(label, key=index, use_container_width=True):
                    if st.session_state.board[index] is None and st.session_state.winner is None:
                        st.session_state.board[index] = st.session_state.player_symbol
                        st.session_state.winner = check_win(st.session_state.board)
                        
                        if st.session_state.winner is None:
                            computer_turn()
                            st.session_state.winner = check_win(st.session_state.board)
                        
                        st.rerun()

    # Phase 5: Display Results & Tally Score
    if st.session_state.winner:
        st.divider()
        
        if not st.session_state.score_tallied:
            if st.session_state.winner == "Tie":
                st.session_state.ties += 1
            elif st.session_state.winner == st.session_state.player_symbol:
                st.session_state.player_score += 1
            else:
                st.session_state.comp_score += 1
            st.session_state.score_tallied = True
            
        if st.session_state.winner == "Tie":
            st.header("It's a Tie! 🤝")
        elif st.session_state.winner == st.session_state.player_symbol:
            st.header("You Win! 🎉")
            st.balloons()  
            if not st.session_state.sound_played:
                play_sound("win.mp3")
                st.session_state.sound_played = True
        else:
            st.header("Computer Wins! 💻")
            st.snow()      
            if not st.session_state.sound_played:
                play_sound("lose.mp3")
                st.session_state.sound_played = True
            
        if st.button("Play Next Round", use_container_width=True):
            reset_game()
            st.rerun()