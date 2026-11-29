using System;

[Serializable]
public enum EventSendMessagePhase
{
	Any,
	Began,
	Ended,
	Moved,
	Canceled,
	Stationary,
	OnFingerUp,
	OnFingerDown,
	OnTap,
	Manual
}
