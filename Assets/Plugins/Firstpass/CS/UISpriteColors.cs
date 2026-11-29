using UnityEngine;

[ExecuteInEditMode]
[AddComponentMenu("NGUI/Examples/Sprite Colors")]
public class UISpriteColors : MonoBehaviour
{
	public UISprite sprite;

	public Color[] colors = new Color[3]
	{
		Color.red,
		Color.yellow,
		Color.green
	};

	public bool started;

	public float duration;

	private float val;

	public void start(float duration)
	{
		started = true;
		this.duration = duration;
		val = 0f;
		Update();
	}

	private void Start()
	{
		val = 0f;
		Update();
	}

	private void Update()
	{
		if (!started || sprite == null || colors.Length == 0)
		{
			return;
		}
		val += Time.deltaTime / duration;
		float num = val;
		num *= (float)(colors.Length - 1);
		int num2 = Mathf.FloorToInt(num);
		Color color = colors[0];
		if (num2 >= 0)
		{
			if (num2 + 1 >= colors.Length)
			{
				color = ((num2 >= colors.Length) ? colors[colors.Length - 1] : colors[num2]);
			}
			else
			{
				float t = num - (float)num2;
				color = Color.Lerp(colors[num2], colors[num2 + 1], t);
			}
		}
		sprite.color = color;
	}
}
