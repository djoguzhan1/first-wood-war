using UnityEngine;

public class SmoothFloat
{
	public SmoothingMode Mode = SmoothingMode.lerp;

	public EasingType Ease = EasingType.Linear;

	private float _target;

	private float _start;

	private float _velocity;

	private float _startTime;

	public float Duration = 0.5f;

	private float _current;

	public float Current
	{
		get
		{
			return _current;
		}
		set
		{
			_current = value;
			_target = value;
		}
	}

	public float Target => _target;

	public float Value
	{
		get
		{
			if (Duration == 0f)
			{
				Duration = 0.5f;
			}
			if (_startTime == 0f)
			{
				_startTime = Time.time;
			}
			float t = Mathf.Clamp01(Easing.EaseInOut(Mathf.Clamp01((Time.time - _startTime) / Duration), Ease, Ease));
			switch (Mode)
			{
			case SmoothingMode.damp:
				_current = Mathf.SmoothDamp(Current, _target, ref _velocity, Duration, float.PositiveInfinity, Time.time - _startTime);
				_startTime = Time.time;
				break;
			case SmoothingMode.lerp:
				_current = Mathf.Lerp(_start, _target, t);
				break;
			case SmoothingMode.slerp:
				_current = Mathf.Lerp(_start, _target, t);
				break;
			case SmoothingMode.smooth:
				_current = Mathf.SmoothStep(_start, _target, t);
				break;
			}
			return Current;
		}
		set
		{
			if (!value.Equals(_target))
			{
				_start = Value;
				_startTime = Time.time;
				_target = value;
			}
		}
	}

	public bool IsComplete => (Time.time - _startTime) / Duration >= 1f;

	public SmoothFloat()
	{
	}

	public SmoothFloat(float f)
	{
		Current = f;
		_start = f;
		_velocity = 0f;
		_target = f;
		_startTime = Time.time;
	}

	public override string ToString()
	{
		return $"[SmoothFloat: Value={Current}]";
	}

	public static implicit operator float(SmoothFloat obj)
	{
		return obj.Value;
	}

	public static implicit operator SmoothFloat(float f)
	{
		return new SmoothFloat(f);
	}
}
