using UnityEngine;

[ExecuteInEditMode]
public class UIRelativePosition : MonoBehaviourExt
{
	public UIAnchor.Side side = UIAnchor.Side.Bottom;

	public Vector3 offsetPosition;

	public Vector3 originalPosition;

	public void Awake()
	{
		Vector3 result = originalPosition;
		correctPosition(ref result);
		result += offsetPosition;
		base.transform.localPosition = result;
	}

	private void correctPosition(ref Vector3 result)
	{
		float num = (float)Screen.width / 2f;
		float num2 = (float)Screen.height / 2f;
		switch (side)
		{
		case UIAnchor.Side.TopLeft:
			result.x -= num;
			result.y += num2;
			break;
		case UIAnchor.Side.TopRight:
			result.x += num;
			result.y += num2;
			break;
		case UIAnchor.Side.BottomLeft:
			result.x -= num;
			result.y -= num2;
			break;
		case UIAnchor.Side.BottomRight:
			result.x += num;
			result.y -= num2;
			break;
		case UIAnchor.Side.Right:
			result.x += num;
			break;
		case UIAnchor.Side.Left:
			result.x -= num;
			break;
		case UIAnchor.Side.Top:
			result.y += num2;
			break;
		case UIAnchor.Side.Bottom:
			result.y -= num2;
			break;
		}
	}
}
