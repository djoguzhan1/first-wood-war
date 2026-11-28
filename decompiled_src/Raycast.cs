using System;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class Raycast : MonoBehaviour
{
	public GameObject moveThis;

	public RaycastHit hit;

	public GameObject[] createThis;

	public float cooldown;

	public float changeCooldown;

	public int selected;

	public GUIText writeThis;

	private float rndNr;

	public virtual void Start()
	{
		writeThis.text = selected.ToString();
	}

	public virtual void Update()
	{
		if (!(cooldown <= 0f))
		{
			cooldown -= Time.deltaTime;
		}
		if (!(changeCooldown <= 0f))
		{
			changeCooldown -= Time.deltaTime;
		}
		Ray ray = Camera.main.ScreenPointToRay(Input.mousePosition);
		if (Physics.Raycast(ray, out hit))
		{
			moveThis.transform.position = hit.point;
			if (Input.GetMouseButton(0) && !(cooldown > 0f))
			{
				UnityEngine.Object.Instantiate(createThis[selected], moveThis.transform.position, moveThis.transform.rotation);
				cooldown = 0.1f;
			}
		}
		if (Input.GetKeyDown("space") && !(changeCooldown > 0f))
		{
			selected++;
			if (selected > UnityScript.Lang.Extensions.get_length((System.Array)createThis) - 1)
			{
				selected = 0;
			}
			writeThis.text = selected.ToString();
			changeCooldown = 0.1f;
		}
		if (Input.GetKeyDown(KeyCode.UpArrow) && !(changeCooldown > 0f))
		{
			selected++;
			if (selected > UnityScript.Lang.Extensions.get_length((System.Array)createThis) - 1)
			{
				selected = 0;
			}
			writeThis.text = selected.ToString();
			changeCooldown = 0.1f;
		}
		if (Input.GetKeyDown(KeyCode.DownArrow) && !(changeCooldown > 0f))
		{
			selected--;
			if (selected < 0)
			{
				selected = UnityScript.Lang.Extensions.get_length((System.Array)createThis) - 1;
			}
			writeThis.text = selected.ToString();
			changeCooldown = 0.1f;
		}
	}

	public virtual void Main()
	{
	}
}
