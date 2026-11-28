using System;
using System.Collections;
using UnityEngine;

public class Firework : MonoBehaviourExt
{
	public enum Event
	{
		OnEnable,
		OnStart,
		OnWindowShow
	}

	[Serializable]
	public class Item
	{
		public enum Type
		{
			ParticleSystem,
			Zoom,
			ParticleSystemAndZoom
		}

		public float delay;

		public GameObject target;

		public Type type;

		public float zoomFactor = 2f;

		private SFXEvent sfx;

		private Firework parent;

		private UIWidget targetWidget;

		public void Play(Firework firework)
		{
			if (!(target == null))
			{
				parent = firework;
				targetWidget = target.GetComponent<UIWidget>();
				sfx = target.GetComponent<SFXEvent>();
				parent.StartCoroutine(startPlay());
			}
		}

		private IEnumerator startPlay()
		{
			Vector3 startScale = target.transform.localScale;
			Color color = Color.white;
			if (type == Type.Zoom || type == Type.ParticleSystemAndZoom)
			{
				target.transform.localScale = startScale * zoomFactor;
				if (targetWidget != null)
				{
					color = targetWidget.color;
					color.a = 0f;
					targetWidget.color = color;
				}
			}
			float time = 0f;
			while (time < delay)
			{
				time += Time.deltaTime;
				if (!parent.gameObject.activeSelf)
				{
					if (type == Type.Zoom || type == Type.ParticleSystemAndZoom)
					{
						target.transform.localScale = startScale;
						if (targetWidget != null)
						{
							color.a = 1f;
							targetWidget.color = color;
						}
					}
					yield break;
				}
				yield return false;
			}
			if ((type == Type.ParticleSystem || type == Type.ParticleSystemAndZoom) && target.particleSystem != null)
			{
				target.particleSystem.Play();
			}
			if (type == Type.Zoom || type == Type.ParticleSystemAndZoom)
			{
				if (targetWidget != null)
				{
					color = targetWidget.color;
					color.a = 0f;
					targetWidget.color = color;
					color.a = 1f;
					TweenColor.Begin(target, 0.5f, color);
				}
				TweenScale.Begin(target, 0.5f, startScale);
			}
			if (sfx != null)
			{
				sfx.OnManual();
			}
		}
	}

	public Event onEvent;

	public bool pauseGameAfterAll;

	[SerializeField]
	public Item[] items;

	private void init()
	{
		if (items == null)
		{
			return;
		}
		float num = 0f;
		Item[] array = items;
		foreach (Item item in array)
		{
			if (item.delay > num)
			{
				num = item.delay;
			}
			item.Play(this);
		}
		if (pauseGameAfterAll)
		{
			StartCoroutine(pauseGame(num));
		}
	}

	private IEnumerator pauseGame(float time)
	{
		yield return new WaitForSeconds(time + 3f);
		Time.timeScale = 0f;
	}

	public void OnShow(WindowExt win)
	{
		if (onEvent == Event.OnWindowShow)
		{
			init();
		}
	}

	public void OnEnable()
	{
		if (onEvent == Event.OnEnable)
		{
			init();
		}
	}

	public void Start()
	{
		if (onEvent == Event.OnStart)
		{
			init();
		}
	}
}
