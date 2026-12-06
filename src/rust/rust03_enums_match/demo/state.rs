// A tiny connection protocol as a state machine: enums carry the data of each state.

#[derive(Debug, Clone, Copy)]
enum State {
    Idle,
    Connecting { attempt: u8 },
    Connected { session: u32 },
    #[cfg(newstate)]
    Draining { pending: usize },
    Closed,
}

#[derive(Debug, Clone, Copy)]
enum Event {
    Connect,
    Timeout,
    Ack(u32),
    Data(usize),
    Close,
}

const MAX_ATTEMPTS: u8 = 3;

fn describe(s: &State) -> String {
    match s {
        State::Idle => "idle".to_string(),
        State::Connecting { attempt } => format!("connecting (attempt {attempt})"),
        State::Connected { session } => format!("connected (session {session})"),
        #[cfg(not(missing))]
        State::Closed => "closed".to_string(),
    }
}

fn step(s: State, e: Event) -> State {
    use Event::*;
    use State::*;
    match (s, e) {
        (Idle, Connect) => Connecting { attempt: 1 },
        (Connecting { attempt }, Timeout) if attempt < MAX_ATTEMPTS => {
            Connecting { attempt: attempt + 1 }
        }
        (Connecting { .. }, Timeout) => Closed,
        (Connecting { .. }, Ack(session)) => Connected { session },
        (Connected { session }, Data(n)) => {
            println!("    session {session}: {n} bytes");
            s
        }
        (_, Close) => Closed,
        (s, e) => {
            println!("    ignored {e:?} in {}", describe(&s));
            s
        }
    }
}

fn main() {
    use Event::*;
    let events = [Connect, Timeout, Ack(7), Data(512), Connect, Close, Data(1)];
    let mut s = State::Idle;
    println!("start: {}", describe(&s));
    for e in events {
        s = step(s, e);
        println!("{e:?} -> {}", describe(&s));
    }
}
