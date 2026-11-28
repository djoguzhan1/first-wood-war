using UnityEngine;

public class SmoothVector3
{
	public EasingType Ease = EasingType.Linear;

	public SmoothingMode Mode = SmoothingMode.lerp;

	private Vector3 _target;

	private Vector3 _start;

	private Vector3 _velocity;

	private float _startTime;

	private Vector3 _current;

	public float Duration = 0.1f;

	public bool Lock;

	public bool IsComplete => (Time.time - _startTime) / Duration >= 1f;

	public Vector3 Target => _target;

	public Vector3 Current
	{
		get
		{
			return _current;
		}
		set
		{
			_current = value;
			_start = value;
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
			Value = new Vector3(value, _target.y, _target.z);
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
			Value = new Vector3(_target.x, value, _target.y);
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
			Value = new Vector3(_target.x, _target.y, value);
		}
	}

	public Vector3 Value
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
			float t = Easing.EaseInOut((double)(Time.time - _startTime) / (double)Duration, Ease, Ease);
			switch (Mode)
			{
			case SmoothingMode.damp:
				_current = Vector3.SmoothDamp(_current, _target, ref _velocity, Duration, float.PositiveInfinity, Time.time - _startTime);
				_startTime = Time.time;
				break;
			case SmoothingMode.lerp:
				_current = Vector3.Lerp(_start, _target, t);
				break;
			case SmoothingMode.slerp:
				_current = Vector3.Slerp(_start, _target, t);
				break;
			case SmoothingMode.smooth:
				_current = new Vector3(Mathf.SmoothStep(_start.x, _target.x, t), Mathf.SmoothStep(_start.y, _target.y, t), Mathf.SmoothStep(_start.z, _target.z, t));
				break;
			}
			if (Lock)
			{
				if (_target.x == _start.x)
				{
					_current.x = _target.x;
				}
				if (_target.y == _start.y)
				{
					_current.y = _target.y;
				}
				if (_target.x == _start.z)
				{
					_current.z = _target.z;
				}
			}
			return _current;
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

	public SmoothVector3()
	{
	}

	public SmoothVector3(float x, float y, float z)
		: this(new Vector3(x, y, z))
	{
	}

	public SmoothVector3(Vector3 value)
	{
		_current = value;
		_target = value;
		_current = value;
		_start = value;
		_startTime = Time.time;
	}

	public override string ToString()
	{
		return $"[SmoothVector3: IsComplete={IsComplete}, Target={Target}, Current={Current}, x={x}, y={y}, z={z}, Value={Value}]";
	}

	public static implicit operator Vector3(SmoothVector3 obj)
	{
		return obj.Value;
	}

	public static implicit operator SmoothVector3(Vector3 obj)
	{
		return new SmoothVector3(obj);
	}
}
