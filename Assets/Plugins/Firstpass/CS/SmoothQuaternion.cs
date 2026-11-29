using UnityEngine;

public class SmoothQuaternion
{
	public SmoothingMode Mode = SmoothingMode.slerp;

	public EasingType Ease = EasingType.Linear;

	private Quaternion _target;

	private Quaternion _start;

	private Vector3 _velocity;

	private float _startTime;

	public float Duration = 0.2f;

	public Quaternion Current;

	public Quaternion Value
	{
		get
		{
			if (Duration == 0f)
			{
				Duration = 0.1f;
			}
			if (_startTime == 0f)
			{
				_startTime = Time.time;
			}
			float t = Easing.EaseInOut((Time.time - _startTime) / Duration, Ease, Ease);
			switch (Mode)
			{
			case SmoothingMode.damp:
				Current = Quaternion.Euler(Vector3.SmoothDamp(Current.eulerAngles, _target.eulerAngles, ref _velocity, Duration, float.PositiveInfinity, Time.time - _startTime));
				_startTime = Time.time;
				break;
			case SmoothingMode.lerp:
				Current = Quaternion.Lerp(_start, _target, t);
				break;
			case SmoothingMode.slerp:
				Current = Quaternion.Slerp(_start, _target, t);
				break;
			case SmoothingMode.smooth:
				Current = Quaternion.Euler(new Vector3(Mathf.SmoothStep(_start.x, _target.x, t), Mathf.SmoothStep(_start.y, _target.y, t), Mathf.SmoothStep(_start.z, _target.z, t)));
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

	public float x
	{
		get
		{
			return Current.x;
		}
		set
		{
			Value = new Quaternion(value, _target.y, _target.z, _target.w);
		}
	}

	public float y
	{
		get
		{
			return Current.y;
		}
		set
		{
			Value = new Quaternion(_target.x, value, _target.y, _target.w);
		}
	}

	public float z
	{
		get
		{
			return Current.z;
		}
		set
		{
			Value = new Quaternion(_target.x, _target.y, value, _target.w);
		}
	}

	public float w
	{
		get
		{
			return Current.w;
		}
		set
		{
			Value = new Quaternion(_target.x, _target.y, _target.z, value);
		}
	}

	public bool IsComplete => (Time.time - _startTime) / Duration >= 1f;

	public SmoothQuaternion()
	{
	}

	public SmoothQuaternion(Quaternion q)
	{
		Current = q;
		_start = q;
		_target = q;
		_startTime = Time.time;
	}

	public static implicit operator Quaternion(SmoothQuaternion obj)
	{
		return obj.Value;
	}

	public static implicit operator SmoothQuaternion(Quaternion q)
	{
		return new SmoothQuaternion(q);
	}
}
