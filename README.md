

# Anki Cozmo Server App

**An open-source project aimed at turning Anki Cozmo into an autonomous, emotionally-driven robotic companion.**

Anki Cozmo is a small interactive robot with surprisingly expressive hardware, but its original software limits much of its potential.

This project aims to go beyond the original experience by developing an independent software system that gives Cozmo the ability to perceive its surroundings, interact with people, develop an internal emotional state and autonomously decide how to behave.

## The Vision

The ultimate goal is to create a robot that doesn't simply execute commands, but behaves as if it had a personality of its own.

A Cozmo capable of:

- **Autonomous behaviour:** Exploring, moving and entertaining itself without constant human interaction.
- **Environmental awareness:** Recognising objects, tracking movement and understanding what is happening around it.
- **Social interaction:** Detecting people, listening to conversations and responding to external stimuli.
- **Emotional simulation:** Developing internal states such as curiosity, boredom, joy, fear and impatience, influencing its behaviour.
- **Individual personality:** Exhibiting different temperaments and behavioural tendencies through configurable emotional parameters.
- **Independent decision-making:** Choosing between possible actions based on its environment, internal state and current circumstances.
- **AI-powered interaction:** Connecting to a locally hosted AI model to enable more advanced conversations, contextual understanding and intelligent responses.

## Local AI Integration

An important part of the project's vision is the possibility of connecting Cozmo to a **user-defined, locally hosted AI model**.

Rather than relying on a predefined cloud service or a single AI provider, users should be able to configure their own AI infrastructure and connect it to the robot.

For example, [Ollama](https://ollama.com/) could be used to run local language models on an external computer, providing Cozmo with additional reasoning, conversational and contextual capabilities.

Both the vision and audio subsystems are designed with this possibility in mind:

- **Vision:** Visual information, object detection and environmental observations can become inputs for an AI model, allowing it to interpret what Cozmo sees.
- **Audio:** Microphone input and speech transcription can provide the AI with conversational context, enabling more natural interactions.
- **Language and reasoning:** A locally hosted model can process these inputs, generate responses and contribute to behavioural decisions.

The intention is to keep this integration flexible: users should be free to choose their own models, hardware and local AI setup.

This makes the project not only a robotic behaviour framework, but also a possible interface between physical robotics and personal, locally hosted AI systems.

## Development

The project uses Python and [PyCozmo](https://github.com/zayfod/pycozmo) to communicate with the original Cozmo hardware, while an external computer provides the processing capabilities required for more advanced perception and behavioural systems.

The software is being developed as a modular behavioural framework, with separate components for environmental perception, emotional processing and robot control.

Current experiments include:

- Computer vision using YOLO and ByteTrack.
- Audio acquisition and speech recognition using Faster-Whisper.
- Environmental and physical state monitoring.
- An initial emotional state model with configurable temperaments.
- Autonomous behavioural architecture.
- Now also cube identification and state.

## Project Status

**Work in progress.**

The project is currently in an experimental development stage. Several perception and emotional-processing components are already implemented, while the complete autonomous decision-making, AI integration and execution system remain under development.

The long-term vision is to make Cozmo feel less like a programmed toy and more like a small autonomous entity, with its own behavioural tendencies, reactions and personality.

i would like to Say It Is not vibe-coded, i use Claude for repeting job as renaming ripetitive module name and waiting readmes, i also
specify in the comment what as he done, that being said the code logic and everything is human made and every line that is functional, not just debug, is human too.

i prefer to say this because i work and im still up doing macro commits
