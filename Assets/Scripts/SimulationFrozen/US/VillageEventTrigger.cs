using System;
using UnityEngine;

[Serializable]
public class VillageEventTrigger : MonoBehaviourExt
{
	public Vector3 neutral;

	public Vector3 player1;

	public Vector3 player2;

	public bool start;

	private Vector3 from;

	private Vector3 to;

	private float timer;

	private float speed;

	public VillageEventTrigger()
	{
		speed = 1f;
	}

	public virtual void onCatch(int playerId)
	{
		if (playerId == 1)
		{
			from = transform.localEulerAngles;
			to = player1;
			start = true;
		}
		if (playerId == 2)
		{
			from = transform.localEulerAngles;
			to = player2;
			start = true;
		}
	}

	public virtual void Update()
	{
		if (start)
		{
			timer += Time.deltaTime / speed;
			if (!(timer > 1f))
			{
				transform.localEulerAngles = Vector3.Lerp(from, to, timer);
				return;
			}
			timer = 0f;
			start = false;
		}
	}
}
