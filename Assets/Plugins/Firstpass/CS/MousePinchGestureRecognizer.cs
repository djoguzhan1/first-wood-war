using UnityEngine;

[AddComponentMenu("FingerGestures/Gesture Recognizers/Mouse Pinch")]
public class MousePinchGestureRecognizer : PinchGestureRecognizer
{
	public string axis = "Mouse ScrollWheel";

	private int requiredFingers = 2;

	private float resetTime;

	protected override int GetRequiredFingerCount()
	{
		return requiredFingers;
	}

	protected override bool CanBegin(FingerGestures.IFingerList touches)
	{
		if (!CheckCanBeginDelegate(touches))
		{
			return false;
		}
		float f = Input.GetAxis(axis);
		if (Mathf.Abs(f) < 0.0001f)
		{
			return false;
		}
		return true;
	}

	protected override void OnBegin(FingerGestures.IFingerList touches)
	{
		ref Vector2 reference = ref base.StartPosition[0];
		ref Vector2 reference2 = ref base.StartPosition[1];
		reference = (reference2 = Input.mousePosition);
		ref Vector2 reference3 = ref base.Position[0];
		ref Vector2 reference4 = ref base.Position[1];
		reference3 = (reference4 = Input.mousePosition);
		delta = 0f;
		RaiseOnPinchBegin();
		delta = DeltaScale * Input.GetAxis(axis);
		resetTime = Time.time + 0.1f;
		RaiseOnPinchMove();
	}

	protected override GestureState OnActive(FingerGestures.IFingerList touches)
	{
		float num = Input.GetAxis(axis);
		if (Mathf.Abs(num) < 0.001f)
		{
			if (resetTime <= Time.time)
			{
				RaiseOnPinchEnd();
				return GestureState.Recognized;
			}
			return GestureState.InProgress;
		}
		resetTime = Time.time + 0.1f;
		ref Vector2 reference = ref base.Position[0];
		ref Vector2 reference2 = ref base.Position[1];
		reference = (reference2 = Input.mousePosition);
		delta = DeltaScale * num;
		RaiseOnPinchMove();
		return GestureState.InProgress;
	}
}
